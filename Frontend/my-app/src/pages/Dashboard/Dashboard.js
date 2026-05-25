import React, { useEffect, useState } from "react";
import {
  PieChart,
  Pie,
  Cell,
  BarChart,
  Bar,
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from "recharts";

function Dashboard() {
  const [analytics, setAnalytics] = useState({
    positive: 0,
    neutral: 0,
    negative: 0,
  });

  const [dailyTrends, setDailyTrends] = useState([]);

  // Load sentiment history
  useEffect(() => {
    const history =
      JSON.parse(localStorage.getItem("sentiment_history")) || [];

    let positive = 0;
    let neutral = 0;
    let negative = 0;

    const trendsMap = {};

    history.forEach((item) => {
      const sentiment = item.sentiment?.toLowerCase();

      if (sentiment === "positive") {
        positive++;
      } else if (sentiment === "neutral") {
        neutral++;
      } else if (sentiment === "negative") {
        negative++;
      }

      // Trends Data
      if (!trendsMap[item.date]) {
        trendsMap[item.date] = {
          date: item.date,
          positive: 0,
          neutral: 0,
          negative: 0,
        };
      }

      trendsMap[item.date][sentiment]++;
    });

    setAnalytics({
      positive,
      neutral,
      negative,
    });

    setDailyTrends(Object.values(trendsMap));
  }, []);

  // Pie Chart Data
  const pieData = [
    {
      name: "Positive",
      value: analytics.positive,
      color: "#10b981",
    },
    {
      name: "Neutral",
      value: analytics.neutral,
      color: "#6b7280",
    },
    {
      name: "Negative",
      value: analytics.negative,
      color: "#ef4444",
    },
  ];

  // Bar Chart Data
  const barData = [
    {
      name: "Positive",
      count: analytics.positive,
      color: "#10b981",
    },
    {
      name: "Neutral",
      count: analytics.neutral,
      color: "#6b7280",
    },
    {
      name: "Negative",
      count: analytics.negative,
      color: "#ef4444",
    },
  ];

  return (
    <div style={{ padding: "20px" }}>
      <h1 style={{ marginBottom: "30px" }}>
        Analytics Dashboard
      </h1>

      {/* Charts Grid */}
      <div
        style={{
          display: "grid",
          gridTemplateColumns:
            "repeat(auto-fit, minmax(450px, 1fr))",
          gap: "20px",
        }}
      >
        {/* Pie Chart */}
        <div
          style={{
            background: "white",
            padding: "20px",
            borderRadius: "12px",
            boxShadow:
              "0 4px 10px rgba(0,0,0,0.1)",
          }}
        >
          <h3>Sentiment Distribution</h3>

          <ResponsiveContainer width="100%" height={300}>
            <PieChart>
              <Pie
                data={pieData}
                dataKey="value"
                nameKey="name"
                outerRadius={100}
                label
              >
                {pieData.map((entry, index) => (
                  <Cell
                    key={index}
                    fill={entry.color}
                  />
                ))}
              </Pie>

              <Tooltip />
              <Legend />
            </PieChart>
          </ResponsiveContainer>
        </div>

        {/* Bar Chart */}
        <div
          style={{
            background: "white",
            padding: "20px",
            borderRadius: "12px",
            boxShadow:
              "0 4px 10px rgba(0,0,0,0.1)",
          }}
        >
          <h3>Sentiment Counts</h3>

          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={barData}>
              <CartesianGrid strokeDasharray="3 3" />

              <XAxis dataKey="name" />
              <YAxis />

              <Tooltip />

              <Bar dataKey="count">
                {barData.map((entry, index) => (
                  <Cell
                    key={index}
                    fill={entry.color}
                  />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* Line Chart */}
        {dailyTrends.length > 0 && (
          <div
            style={{
              background: "white",
              padding: "20px",
              borderRadius: "12px",
              boxShadow:
                "0 4px 10px rgba(0,0,0,0.1)",
              gridColumn: "1 / -1",
            }}
          >
            <h3>Sentiment Trends Over Time</h3>

            <ResponsiveContainer width="100%" height={300}>
              <LineChart data={dailyTrends}>
                <CartesianGrid strokeDasharray="3 3" />

                <XAxis dataKey="date" />
                <YAxis />

                <Tooltip />
                <Legend />

                <Line
                  type="monotone"
                  dataKey="positive"
                  stroke="#10b981"
                />

                <Line
                  type="monotone"
                  dataKey="neutral"
                  stroke="#6b7280"
                />

                <Line
                  type="monotone"
                  dataKey="negative"
                  stroke="#ef4444"
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
        )}
      </div>
    </div>
  );
}

export default Dashboard;