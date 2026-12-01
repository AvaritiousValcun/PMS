import React, { useMemo } from 'react';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Tooltip,
  Legend,
  Filler,
} from 'chart.js';
import { Line } from 'react-chartjs-2';
import type { MonthlyTrendPoint } from '@/types/api';

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Tooltip, Legend, Filler);

const SERIES: Array<{ key: 'employee' | 'employer' | 'total'; label: string; color: string }> = [
  { key: 'employee', label: 'Employee', color: '#F3E308' },
  { key: 'employer', label: 'Employer', color: '#6C8494' },
  { key: 'total', label: 'Total', color: '#10B981' },
];

const TrendChart: React.FC<{ data: MonthlyTrendPoint[]; title: string }> = ({ data, title }) => {
  const { labels, datasets } = useMemo(() => {
    const labels = data.map((d) => d.month);
    const datasets = SERIES.filter((s) => data.some((d) => d[s.key] !== undefined)).map((s) => ({
      label: s.label,
      data: data.map((d) => Number(d[s.key] ?? 0)),
      borderColor: s.color,
      backgroundColor: `${s.color}22`,
      tension: 0.35,
      pointRadius: 2,
      fill: s.key === 'total',
    }));
    return { labels, datasets };
  }, [data]);

  return (
    <div className="chart-wrap">
      <p className="mb-3 font-display text-sm font-semibold text-[#E8F2F6]">{title}</p>
      {data.length === 0 ? (
        <p className="py-10 text-center text-xs text-[#6C8494]">No data for this period yet.</p>
      ) : (
        <Line
          data={{ labels, datasets }}
          options={{
            responsive: true,
            plugins: { legend: { labels: { color: '#A0B4BE', boxWidth: 10, font: { size: 11 } } } },
            scales: {
              x: { ticks: { color: '#6C8494', font: { size: 10 } }, grid: { color: '#1C2F38' } },
              y: { ticks: { color: '#6C8494', font: { size: 10 } }, grid: { color: '#1C2F38' } },
            },
          }}
        />
      )}
    </div>
  );
};

export default TrendChart;
