from __future__ import annotations

import os
from typing import Any, Dict, List, TypedDict

from dotenv import load_dotenv
from groq import BadRequestError
from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage
from langchain_groq import ChatGroq
from langgraph.graph import END, StateGraph

from app.tools import TOOLS, run_clear_form, run_validate_interaction

load_dotenv()


class AgentState(TypedDict):
    user_message: str
    current_form: Dict[str, Any]
    messages: List[Any]
    final_form: Dict[str, Any]
    assistant_message: str


SYSTEM_PROMPT = """
You are an AI assistant for a Pharma CRM Log HCP Interaction screen.
Your primary job is to keep the form data accurate by calling tools.

Rules:
1) Always call one or more tools when the user asks to log, edit, add materials/samples, set outcomes, suggest follow-ups, validate completeness, or clear/reset form.
2) Never fabricate unknown details. Keep existing values unless user asks to change.
3) Return concise confirmation after tool usage.
4) Extract entities from user text dynamically. Do not hardcode names, sentiment, or materials.
5) Interpret relative dates/time and pass normalized values when possible.
"""


PRIMARY_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
FALLBACK_MODEL = os.getenv("GROQ_FALLBACK_MODEL", "llama-3.3-70b-versatile")


def _build_llm(model_name: str) -> ChatGroq:
    return ChatGroq(
        model=model_name,
        api_key=os.getenv("GROQ_API_KEY"),
        temperature=0.1,
    )


llm = _build_llm(PRIMARY_MODEL)
llm_with_tools = llm.bind_tools(TOOLS)


def _invoke_with_model_fallback(messages: List[Any], with_tools: bool = False) -> Any:
    global llm, llm_with_tools
    try:
        model = llm_with_tools if with_tools else llm
        return model.invoke(messages)
    except BadRequestError as exc:
        message = str(exc).lower()
        if "decommissioned" not in message and "no longer supported" not in message:
            raise
        llm = _build_llm(FALLBACK_MODEL)
        llm_with_tools = llm.bind_tools(TOOLS)
        model = llm_with_tools if with_tools else llm
        return model.invoke(messages)


def _assistant_node(state: AgentState) -> AgentState:
    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(
            content=(
                "Current form JSON:\n"
                f"{state['current_form']}\n\n"
                f"User request:\n{state['user_message']}"
            )
        ),
    ]
    response = _invoke_with_model_fallback(messages, with_tools=True)
    return {"messages": [response]}


def _tool_node(state: AgentState) -> AgentState:
    updated_form = dict(state["current_form"])
    tool_messages: List[ToolMessage] = []
    tool_results: List[Dict[str, Any]] = []
    assistant_message = "Updated the interaction."
    for call in state["messages"][-1].tool_calls:
        tool = next((t for t in TOOLS if t.name == call["name"]), None)
        if tool is None:
            continue
        tool_name = call["name"]
        args = dict(call["args"])
        if tool_name == "validate_interaction":
            tool_result = run_validate_interaction(updated_form)
        elif tool_name == "clear_form":
            tool_result = run_clear_form()
        else:
            args["current_form"] = updated_form
            tool_result = tool.invoke(args)
        if isinstance(tool_result, dict):
            tool_results.append(tool_result)
        if isinstance(tool_result, dict) and "form_data" in tool_result:
            updated_form = tool_result["form_data"]
        tool_messages.append(
            ToolMessage(
                content=str(tool_result),
                tool_call_id=call["id"],
            )
        )
    if tool_messages:
        followup = _invoke_with_model_fallback(
            [
                SystemMessage(
                    content="Write a short user-facing confirmation of what was updated."
                ),
                HumanMessage(
                    content=(
                        f"User request: {state['user_message']}\n"
                        f"Updated form: {updated_form}\n"
                        f"Tool outputs: {tool_results}"
                    )
                ),
            ]
        )
        assistant_message = followup.content
    return {
        "messages": tool_messages,
        "final_form": updated_form,
        "assistant_message": assistant_message,
    }


def _should_run_tools(state: AgentState) -> str:
    last = state["messages"][-1]
    if getattr(last, "tool_calls", None):
        return "tools"
    return "end"


graph_builder = StateGraph(AgentState)
graph_builder.add_node("assistant", _assistant_node)
graph_builder.add_node("tools", _tool_node)
graph_builder.set_entry_point("assistant")
graph_builder.add_conditional_edges(
    "assistant",
    _should_run_tools,
    {"tools": "tools", "end": END},
)
graph_builder.add_edge("tools", END)
graph = graph_builder.compile()


def run_agent(user_message: str, current_form: Dict[str, Any]) -> Dict[str, Any]:
    result = graph.invoke(
        {
            "user_message": user_message,
            "current_form": current_form,
            "messages": [],
            "final_form": current_form,
            "assistant_message": "I reviewed your request.",
        }
    )
    fallback_message = "I understood your message, but no structured update was applied."
    return {
        "assistant_message": result.get("assistant_message", fallback_message),
        "form_data": result.get("final_form", current_form),
    }
