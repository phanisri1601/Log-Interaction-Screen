import { useEffect } from "react";
import { useDispatch } from "react-redux";
import InteractionForm from "./components/InteractionForm";
import ChatPanel from "./components/ChatPanel";
import { getLatestInteraction } from "./api";
import { setError, setFormData } from "./store/interactionSlice";

export default function App() {
  const dispatch = useDispatch();

  useEffect(() => {
    const loadLatest = async () => {
      try {
        const response = await getLatestInteraction();
        dispatch(setFormData(response.form_data));
      } catch (error) {
        dispatch(setError(error.message));
      }
    };
    loadLatest();
  }, [dispatch]);

  return (
    <main className="page">
      <InteractionForm />
      <ChatPanel />
    </main>
  );
}
