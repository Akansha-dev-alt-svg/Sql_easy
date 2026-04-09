import { useState } from 'react';

function SQLDisplay({ sql, explanation, onExplain, explaining, disabled }) {
  const [copied, setCopied] = useState(false);

  const handleCopy = async () => {
    if (!sql || !navigator.clipboard) {
      return;
    }

    try {
      await navigator.clipboard.writeText(sql);
      setCopied(true);
      window.setTimeout(() => setCopied(false), 1500);
    } catch {
      setCopied(false);
    }
  };

  return (
    <section className="panel-card sql-panel">
      <div className="panel-header sql-panel-header">
        <div className="panel-heading-group">
          <span className="panel-kicker">GENERATED SQL</span>
          <span className="confidence-badge">HIGH CONFIDENCE</span>
        </div>

        <div className="sql-actions">
          <button type="button" className="ghost-button" onClick={handleCopy} disabled={!sql}>
            <CopyIcon />
            {copied ? 'Copied' : 'Copy'}
          </button>
          <button type="button" className="ghost-button" onClick={onExplain} disabled={disabled || explaining}>
            <InfoIcon />
            {explaining ? 'Explaining...' : 'Explain'}
          </button>
        </div>
      </div>

      <div className="panel-body">
        <pre className="sql-code-block">
          <code>{sql || 'Your generated SQL will appear here once you ask a question.'}</code>
        </pre>

        {explanation && (
          <div className="explanation-panel">
            <div className="explanation-title">AI summary</div>
            <p className="explanation-text">{explanation}</p>
          </div>
        )}
      </div>
    </section>
  );
}

function CopyIcon() {
  return (
    <svg viewBox="0 0 24 24" aria-hidden="true">
      <path d="M16 1H6c-1.1 0-2 .9-2 2v12h2V3h10V1zm3 4H10c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h9c1.1 0 2-.9 2-2V7c0-1.1-.9-2-2-2zm0 16h-9V7h9v14z" fill="currentColor" />
    </svg>
  );
}

function InfoIcon() {
  return (
    <svg viewBox="0 0 24 24" aria-hidden="true">
      <path d="M11 7h2V5h-2v2zm1-5C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm1 15h-2v-6h2v6z" fill="currentColor" />
    </svg>
  );
}

export default SQLDisplay;
