function QueryInput({ question, onQuestionChange, onSubmit, loading, suggestions, onSuggestionSelect }) {
  return (
    <section className="hero-panel">
      <div className="hero-glow hero-glow-left" />
      <div className="hero-glow hero-glow-right" />

      <div className="hero-content">
        <span className="hero-badge">
          <SparkIcon />
          Ask questions about your business data
        </span>

        <h1 className="hero-title">What do you want to know?</h1>

        <form className="query-shell" onSubmit={onSubmit}>
          <label htmlFor="question" className="visually-hidden">
            Ask a question about your data
          </label>

          <textarea
            id="question"
            className="query-textarea"
            value={question}
            onChange={(event) => onQuestionChange(event.target.value)}
            placeholder="Ask a question about your data..."
            rows="3"
          />

          <div className="query-shell-footer">
            <div className="query-helper">
              <SparkIcon />
              AI translates natural language to SQL
            </div>

            <button className="query-submit" type="submit" disabled={loading}>
              {loading ? '...' : <ArrowIcon />}
            </button>
          </div>
        </form>

        <div className="suggestion-row" aria-label="Sample questions">
          {suggestions.map((suggestion) => (
            <button
              key={suggestion}
              type="button"
              className="suggestion-chip"
              onClick={() => onSuggestionSelect(suggestion)}
            >
              {suggestion}
            </button>
          ))}
        </div>
      </div>
    </section>
  );
}

function SparkIcon() {
  return (
    <svg viewBox="0 0 24 24" aria-hidden="true">
      <path
        d="M12 2l1.5 4.5L18 8l-4.5 1.5L12 14l-1.5-4.5L6 8l4.5-1.5L12 2zm7 10l.9 2.6L22.5 16l-2.6.9L19 19.5l-.9-2.6L15.5 16l2.6-.9L19 12zm-14 1l1 2.8L9 17l-3 1.2L5 21l-1-2.8L1 17l3-1.2L5 13z"
        fill="currentColor"
      />
    </svg>
  );
}

function ArrowIcon() {
  return (
    <svg viewBox="0 0 24 24" aria-hidden="true">
      <path
        d="M12 5l.7.7-5.1 5.1H20v1H7.6l5.1 5.1-.7.7L5.8 11.5 12 5z"
        fill="currentColor"
      />
    </svg>
  );
}

export default QueryInput;
