function ResultTable({ columns, rows }) {
  if (!rows.length) {
    return <div className="empty-state">Run a query to inspect the returned rows.</div>;
  }

  return (
    <div className="table-shell">
      <table className="result-table">
        <thead>
          <tr>
            {columns.map((column) => (
              <th key={column}>{formatColumnLabel(column)}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((row, index) => (
            <tr key={index}>
              {columns.map((column) => (
                <td key={`${index}-${column}`}>{formatCellValue(row[column])}</td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function formatColumnLabel(value) {
  return value.replace(/_/g, ' ');
}

function formatCellValue(value) {
  if (value === null || value === undefined) {
    return '-';
  }

  if (typeof value === 'number') {
    return Number.isInteger(value) ? value : value.toFixed(2);
  }

  return value;
}

export default ResultTable;
