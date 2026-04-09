import { useState } from 'react';
import QueryInput from '../components/QueryInput';
import SQLDisplay from '../components/SQLDisplay';
import ResultTable from '../components/ResultTable';
import ChartView from '../components/ChartView';
import { explainSQL, generateSQL, runQuery } from '../api';

const INITIAL_QUESTION = 'What do the top 5 customers by spending look like?';
const SUGGESTED_QUESTIONS = [
  'Top 5 customers by spending',
  'Total revenue by product category',
  'Orders per city',
  'Most popular products',
];
const SCHEMA_TABLES = ['customers', 'orders', 'payments', 'products'];

function Dashboard() {
  const [question, setQuestion] = useState(INITIAL_QUESTION);
  const [sql, setSql] = useState('');
  const [explanation, setExplanation] = useState('');
  const [columns, setColumns] = useState([]);
  const [rows, setRows] = useState([]);
  const [loading, setLoading] = useState(false);
  const [explaining, setExplaining] = useState(false);
  const [activeTab, setActiveTab] = useState('table');
  const [error, setError] = useState('');

  const handleSubmit = async (event) => {
    event.preventDefault();
    setLoading(true);
    setError('');
    setExplanation('');

    try {
      const generated = await generateSQL(question);
      setSql(generated.sql);

      const queryResult = await runQuery(generated.sql);
      setColumns(queryResult.columns);
      setRows(queryResult.rows);
    } catch (requestError) {
      const message =
        requestError?.response?.data?.detail ||
        'Unable to generate a valid query. Please rephrase your question.';
      setError(message);
      setSql('');
      setColumns([]);
      setRows([]);
    } finally {
      setLoading(false);
    }
  };

  const handleExplain = async () => {
    if (!sql) {
      return;
    }

    setExplaining(true);
    setError('');

    try {
      const result = await explainSQL(sql);
      setExplanation(result.explanation);
    } catch (requestError) {
      const message = requestError?.response?.data?.detail || 'Unable to explain this query right now.';
      setError(message);
    } finally {
      setExplaining(false);
    }
  };

  return (
    <div className="explorer-layout">
      <aside className="schema-sidebar">
        <div className="schema-sidebar-header">
          <div className="schema-icon-wrap">
            <DatabaseIcon />
          </div>
          <div>
            <div className="sidebar-title">Database Schema</div>
            <div className="sidebar-subtitle">Available tables</div>
          </div>
        </div>

        <nav className="schema-nav" aria-label="Database tables">
          {SCHEMA_TABLES.map((table) => (
            <button key={table} type="button" className="schema-link">
              <ChevronIcon />
              <TableIcon />
              <span>{table}</span>
            </button>
          ))}
        </nav>
      </aside>

      <main className="explorer-main">
        <header className="explorer-topbar">
          <div className="brand-mark">
            <DatabaseIcon />
          </div>
          <div>
            <div className="brand-row">
              <h1 className="brand-title">SQL Explorer</h1>
              <span className="brand-badge">PRO</span>
            </div>
            <p className="brand-subtitle">Natural Language to Insights</p>
          </div>
        </header>

        <QueryInput
          question={question}
          onQuestionChange={setQuestion}
          onSubmit={handleSubmit}
          loading={loading}
          suggestions={SUGGESTED_QUESTIONS}
          onSuggestionSelect={setQuestion}
        />

        {error && (
          <div className="error-banner" role="alert">
            {error}
          </div>
        )}

        <div className="content-stack">
          <SQLDisplay
            sql={sql}
            explanation={explanation}
            onExplain={handleExplain}
            explaining={explaining}
            disabled={!sql}
          />

          <section className="panel-card result-card-shell">
            <div className="panel-header result-header">
              <div className="panel-heading-group">
                <h2 className="panel-title">Results</h2>
                <span className="count-badge">{rows.length} rows</span>
              </div>

              <div className="view-toggle" role="tablist" aria-label="Result views">
                <button
                  type="button"
                  className={`view-toggle-button ${activeTab === 'table' ? 'is-active' : ''}`}
                  onClick={() => setActiveTab('table')}
                >
                  <TableIcon />
                  Table
                </button>
                <button
                  type="button"
                  className={`view-toggle-button ${activeTab === 'chart' ? 'is-active' : ''}`}
                  onClick={() => setActiveTab('chart')}
                >
                  <ChartIcon />
                  Chart
                </button>
              </div>
            </div>

            <div className="panel-body result-panel-body">
              {activeTab === 'table' ? (
                <ResultTable columns={columns} rows={rows} />
              ) : (
                <div className="chart-panel">
                  <ChartView columns={columns} rows={rows} />
                </div>
              )}
            </div>
          </section>
        </div>
      </main>
    </div>
  );
}

function DatabaseIcon() {
  return (
    <svg viewBox="0 0 24 24" aria-hidden="true">
      <path d="M12 3C7 3 3 4.8 3 7v10c0 2.2 4 4 9 4s9-1.8 9-4V7c0-2.2-4-4-9-4zm0 2c4.4 0 7 .9 7 2s-2.6 2-7 2-7-.9-7-2 2.6-2 7-2zm0 6c4.4 0 7-.9 7-2v3c0 1.1-2.6 2-7 2s-7-.9-7-2V9c0 1.1 2.6 2 7 2zm0 6c4.4 0 7-.9 7-2v2c0 1.1-2.6 2-7 2s-7-.9-7-2v-2c0 1.1 2.6 2 7 2z" fill="currentColor" />
    </svg>
  );
}

function TableIcon() {
  return (
    <svg viewBox="0 0 24 24" aria-hidden="true">
      <path d="M4 5h16v14H4V5zm2 2v3h4V7H6zm6 0v3h6V7h-6zM6 12v5h4v-5H6zm6 0v5h6v-5h-6z" fill="currentColor" />
    </svg>
  );
}

function ChartIcon() {
  return (
    <svg viewBox="0 0 24 24" aria-hidden="true">
      <path d="M5 19V9h3v10H5zm5 0V5h3v14h-3zm5 0v-7h3v7h-3z" fill="currentColor" />
    </svg>
  );
}

function ChevronIcon() {
  return (
    <svg viewBox="0 0 24 24" aria-hidden="true">
      <path d="M10 7l5 5-5 5-1.4-1.4 3.6-3.6-3.6-3.6L10 7z" fill="currentColor" />
    </svg>
  );
}

export default Dashboard;
