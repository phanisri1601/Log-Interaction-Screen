import { createSlice } from "@reduxjs/toolkit";

const initialState = {
  formData: {
    hcp_name: "",
    interaction_type: "",
    date: "",
    time: "",
    attendees: [],
    topics_discussed: "",
    materials_shared: [],
    samples_distributed: [],
    sentiment: "neutral",
    outcomes: "",
    follow_up_actions: "",
  },
  messages: [
    {
      role: "assistant",
      content:
        "Log interaction details here (e.g., \"Met Dr. Smith, discussed product efficacy, positive sentiment, shared brochure\").",
    },
  ],
  loading: false,
  error: "",
};

const interactionSlice = createSlice({
  name: "interaction",
  initialState,
  reducers: {
    setLoading(state, action) {
      state.loading = action.payload;
    },
    setError(state, action) {
      state.error = action.payload;
    },
    pushMessage(state, action) {
      state.messages.push(action.payload);
    },
    setFormData(state, action) {
      state.formData = action.payload;
    },
    applyAgentResponse(state, action) {
      state.formData = action.payload.form_data;
      state.messages.push({
        role: "assistant",
        content: action.payload.assistant_message,
      });
    },
  },
});

export const { setLoading, setError, pushMessage, setFormData, applyAgentResponse } =
  interactionSlice.actions;
export default interactionSlice.reducer;
