import { useState } from "react";
import { useDispatch, useSelector } from "react-redux";
import {
  applyAgentResponse,
  pushMessage,
  setError,
  setLoading,
} from "../store/interactionSlice";
import { sendChatMessage } from "../api";

export default function ChatPanel() {
  const [input, setInput] = useState("");
  const dispatch = useDispatch();
  const { messages, formData, loading, error } = useSelector((state) => state.interaction);

  const onSubmit = async (e) => {
    e.preventDefault();
    if (!input.trim()) return;
    const message = input.trim();
    setInput("");
    dispatch(pushMessage({ role: "user", content: message }));
    dispatch(setLoading(true));
    dispatch(setError(""));
    try {
      const response = await sendChatMessage({
        message,
        form_data: formData,
      });
      dispatch(applyAgentResponse(response));
    } catch (err) {
      dispatch(setError(err.message));
    } finally {
      dispatch(setLoading(false));
    }
  };

  return (
    <section className="panel right-panel">
      <div className="chat-card">
        <h3>AI Assistant</h3>
        <p className="chat-subtitle">Log interaction via chat</p>
        <div className="chat-thread">
          {messages.map((msg, index) => (
            <div key={`${msg.role}-${index}`} className={`bubble ${msg.role}`}>
              {msg.content}
            </div>
          ))}
          {loading ? <div className="bubble assistant">Updating interaction...</div> : null}
        </div>
        {error ? <p className="error-text">{error}</p> : null}
        <form onSubmit={onSubmit} className="chat-input-row">
          <input
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Describe interaction..."
          />
          <button type="submit" disabled={loading}>
            Log
          </button>
        </form>
      </div>
    </section>
  );
}
