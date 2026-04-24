import { useSelector } from "react-redux";

function ReadOnlyField({ label, value, placeholder }) {
  return (
    <div className="field">
      <label>{label}</label>
      <input value={value} placeholder={placeholder} readOnly />
    </div>
  );
}

export default function InteractionForm() {
  const formData = useSelector((state) => state.interaction.formData);
  const interactionType = formData.interaction_type || "Meeting";

  return (
    <section className="panel left-panel">
      <h2>Log HCP Interaction</h2>
      <div className="form-card">
        <h3>Interaction Details</h3>
        <div className="form-grid">
          <ReadOnlyField
            label="HCP Name"
            value={formData.hcp_name}
            placeholder="Search or select HCP..."
          />
          <div className="field">
            <label>Interaction Type</label>
            <select value={interactionType} disabled>
              <option>Meeting</option>
              <option>Call</option>
              <option>Email</option>
              <option>Conference</option>
            </select>
          </div>
          <div className="field">
            <label>Date</label>
            <input type="date" value={formData.date || ""} readOnly />
          </div>
          <div className="field">
            <label>Time</label>
            <input type="time" value={formData.time || ""} readOnly />
          </div>
        </div>
        <ReadOnlyField
          label="Attendees"
          value={formData.attendees.join(", ")}
          placeholder="Enter names or search..."
        />
        <div className="field">
          <label>Topics Discussed</label>
          <textarea value={formData.topics_discussed} readOnly placeholder="Key discussion points" />
        </div>
        <h4 className="section-title">Materials Shared / Samples Distributed</h4>
        <ReadOnlyField
          label="Materials Shared"
          value={formData.materials_shared.join(", ")}
          placeholder="No materials added"
        />
        <ReadOnlyField
          label="Samples Distributed"
          value={formData.samples_distributed.join(", ")}
          placeholder="No samples added"
        />
        <ReadOnlyField label="Sentiment" value={formData.sentiment} placeholder="neutral" />
        <div className="field">
          <label>Outcomes</label>
          <textarea value={formData.outcomes} readOnly placeholder="Key outcomes" />
        </div>
        <div className="field">
          <label>Follow-up Actions</label>
          <textarea
            value={formData.follow_up_actions}
            readOnly
            placeholder="Next steps or tasks"
          />
        </div>
      </div>
    </section>
  );
}
