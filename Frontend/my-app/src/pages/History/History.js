// src/pages/History.js

import React, { useEffect, useState } from "react";

function History() {
  const [history, setHistory] = useState([]);

  // Load History
  useEffect(() => {
    const storedHistory =
      JSON.parse(localStorage.getItem("sentiment_history")) || [];

    // Latest first
    const reversedHistory = [...storedHistory].reverse();

    setHistory(reversedHistory);
  }, []);

  // Delete Prediction
  const deletePrediction = (indexToDelete) => {
    const confirmDelete = window.confirm(
      "Are you sure you want to delete this prediction?"
    );

    if (!confirmDelete) return;

    // Remove selected item
    const updatedHistory = history.filter(
      (_, index) => index !== indexToDelete
    );

    setHistory(updatedHistory);

    // Save updated data
    localStorage.setItem(
      "sentiment_history",
      JSON.stringify([...updatedHistory].reverse())
    );
  };

  // Sentiment Colors
  const getSentimentColor = (sentiment) => {
    switch (sentiment?.toLowerCase()) {
      case "positive":
        return "#10b981";

      case "negative":
        return "#ef4444";

      default:
        return "#6b7280";
    }
  };

  return (
    <div
      style={{
        background: "white",
        borderRadius: "12px",
        padding: "2rem",
        boxShadow: "0 4px 20px rgba(0,0,0,0.08)",
      }}
    >
      {/* Header */}
      <div
        style={{
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          marginBottom: "1.5rem",
          flexWrap: "wrap",
          gap: "1rem",
        }}
      >
        <h1>Prediction History</h1>

        <p style={{ color: "#718096" }}>
          Total predictions: {history.length}
        </p>
      </div>

      {/* Empty State */}
      {history.length === 0 ? (
        <div
          style={{
            textAlign: "center",
            padding: "3rem",
            color: "#718096",
          }}
        >
          <p>
            No predictions yet. Try analyzing some text!
          </p>
        </div>
      ) : (
        <div style={{ overflowX: "auto" }}>
          <table
            style={{
              width: "100%",
              borderCollapse: "collapse",
            }}
          >
            <thead>
              <tr>
                <th style={tableHeader}>Text</th>
                <th style={tableHeader}>Sentiment</th>
                <th style={tableHeader}>Confidence</th>
                <th style={tableHeader}>Date</th>
                <th style={tableHeader}>Action</th>
              </tr>
            </thead>

            <tbody>
              {history.map((item, index) => (
                <tr key={index}>
                  {/* Text */}
                  <td style={tableCell}>
                    {item.text?.length > 100
                      ? item.text.substring(0, 100) + "..."
                      : item.text}
                  </td>

                  {/* Sentiment */}
                  <td style={tableCell}>
                    <span
                      style={{
                        display: "inline-block",
                        padding: "0.3rem 0.8rem",
                        borderRadius: "20px",
                        background: getSentimentColor(
                          item.sentiment
                        ),
                        color: "white",
                        fontWeight: "600",
                        textTransform: "capitalize",
                      }}
                    >
                      {item.sentiment}
                    </span>
                  </td>

                  {/* Confidence */}
                  <td style={tableCell}>
                    {item.confidence}%
                  </td>

                  {/* Date */}
                  <td style={tableCell}>
                    {item.date}
                  </td>

                  {/* Delete */}
                  <td style={tableCell}>
                    <button
                      onClick={() =>
                        deletePrediction(index)
                      }
                      style={{
                        background: "#ef4444",
                        color: "white",
                        border: "none",
                        padding: "0.5rem 1rem",
                        borderRadius: "6px",
                        cursor: "pointer",
                      }}
                    >
                      Delete
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}

// Styles
const tableHeader = {
  textAlign: "left",
  padding: "1rem",
  background: "#f7fafc",
  borderBottom: "2px solid #e2e8f0",
};

const tableCell = {
  padding: "1rem",
  borderBottom: "1px solid #e2e8f0",
};

export default History;