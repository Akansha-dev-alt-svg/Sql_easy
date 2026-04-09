import { useEffect, useRef } from 'react';
import Chart from 'chart.js/auto';

function ChartView({ columns, rows }) {
  const canvasRef = useRef(null);
  const chartRef = useRef(null);

  useEffect(() => {
    if (!canvasRef.current) {
      return undefined;
    }

    if (chartRef.current) {
      chartRef.current.destroy();
      chartRef.current = null;
    }

    const chartConfig = buildChartConfig(columns, rows);
    if (!chartConfig) {
      return undefined;
    }

    chartRef.current = new Chart(canvasRef.current, chartConfig);

    return () => {
      if (chartRef.current) {
        chartRef.current.destroy();
        chartRef.current = null;
      }
    };
  }, [columns, rows]);

  if (!rows.length) {
    return <div className="empty-state">Run a query to visualize the result set.</div>;
  }

  if (!buildChartConfig(columns, rows)) {
    return (
      <div className="empty-state">
        The current result shape is not chart-friendly yet. Try a query that returns one label column and one numeric column.
      </div>
    );
  }

  return <canvas ref={canvasRef} height="120" />;
}

function buildChartConfig(columns, rows) {
  const labelColumn = columns.find((column) => typeof rows[0]?.[column] === 'string');
  const secondaryLabelColumn = columns.find(
    (column) => column !== labelColumn && typeof rows[0]?.[column] === 'string'
  );
  const valueColumn = columns.find((column) => typeof rows[0]?.[column] === 'number');

  if (!labelColumn || !valueColumn) {
    return null;
  }

  return {
    type: 'bar',
    data: {
      labels: rows.map((row) => row[labelColumn]),
      datasets: [
        {
          label: valueColumn,
          data: rows.map((row) => row[valueColumn]),
          backgroundColor: 'rgba(70, 126, 255, 0.26)',
          borderColor: '#4f8dff',
          borderWidth: 1.5,
          borderRadius: 16,
          borderSkipped: false,
          hoverBackgroundColor: 'rgba(123, 103, 255, 0.35)',
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          display: false,
        },
        tooltip: {
          backgroundColor: '#07111f',
          borderColor: 'rgba(101, 151, 255, 0.24)',
          borderWidth: 1,
          titleColor: '#f5f7ff',
          bodyColor: '#8fb5ff',
          padding: 12,
          callbacks: {
            title: (items) => items[0]?.label || '',
            label: (context) => `${valueColumn}: ${context.raw}`,
            afterLabel: (context) => {
              if (!secondaryLabelColumn) {
                return '';
              }

              return `${secondaryLabelColumn.replace(/_/g, ' ')} : ${rows[context.dataIndex][secondaryLabelColumn]}`;
            },
          },
        },
      },
      scales: {
        y: {
          beginAtZero: true,
          ticks: {
            color: '#8190b8',
          },
          grid: {
            color: 'rgba(129, 144, 184, 0.16)',
            borderDash: [4, 4],
          },
        },
        x: {
          ticks: {
            color: '#7f8aad',
            maxRotation: 45,
            minRotation: 45,
          },
          grid: {
            display: false,
          },
        },
      },
    },
  };
}

export default ChartView;
