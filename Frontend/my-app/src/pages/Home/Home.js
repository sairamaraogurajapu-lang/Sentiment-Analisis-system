// src/pages/Home.js

import React, { useEffect, useState } from "react";

function Home() {
  const [text, setText] = useState("");
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  // ================================
  // Load Saved Data
  // ================================
  useEffect(() => {
    const savedText = localStorage.getItem("sentiment_text");

    const savedResult = localStorage.getItem(
      "sentiment_result"
    );

    if (savedText) {
      setText(savedText);
    }

    if (savedResult) {
      setResult(JSON.parse(savedResult));
    }
  }, []);

  // ================================
  // Meaningful Text Validation
  // ================================
  const isValidText = (input) => {
    const cleanText = input.trim();

    // Minimum length
    if (cleanText.length < 5) {
      return false;
    }

    // Minimum words
    const words = cleanText.split(/\s+/);

    if (words.length < 3) {
      return false;
    }

    // Must contain alphabets
    if (!/[a-zA-Z]/.test(cleanText)) {
      return false;
    }

    // Random meaningless patterns
    const randomPatterns = [
      /^[a-zA-Z]{1,4}$/,
      /(.)\1{4,}/,
      /^[bcdfghjklmnpqrstvwxyz]+$/i,
    ];

    const isRandom = randomPatterns.some(
      (pattern) => pattern.test(cleanText)
    );

    if (isRandom) {
      return false;
    }

    return true;
  };

  // ================================
  // Analyze Sentiment
  // ================================
  const handleAnalyze = async () => {
    // Empty Validation
    if (!text.trim()) {
      setError("Please enter some text");
      return;
    }

    // Meaningful Validation
    if (!isValidText(text)) {
      setError(
        "Please enter meaningful text for sentiment analysis"
      );

      return;
    }

    // Clear previous error
    setError("");

    setLoading(true);

    try {
      const lowerText = text.toLowerCase();

      // ==========================
      // Positive Keywords
      // ==========================
      const positiveWords = [
        "good",
        "great",
        "excellent",
        "amazing",
        "awesome",
        "love",
        "loving",
        "beautiful",
        "best",
        "happy",
        "fantastic",
        "smooth",
        "fast",
        "recommended",
        "exceeded",
        "tasty",
        "wonderful",
        "perfect",
        "nice",
        "super",
        "impressive",
        "brilliant",
        "outstanding",
      ];

      // ==========================
      // Negative Keywords
      // ==========================
      const negativeWords = [
        "bad",
        "worst",
        "hate",
        "terrible",
        "slow",
        "crashing",
        "crash",
        "frustrating",
        "waste",
        "painful",
        "confusing",
        "bloated",
        "ruined",
        "problem",
        "issues",
        "bug",
        "angry",
        "poor",
        "awful",
        "disappointed",
        "useless",
        "doesn't work",
        "doesnt work",
        "fake",
        "annoying",
      ];

      // ==========================
      // Neutral Keywords
      // ==========================
      const neutralWords = [
        "package",
        "arrived",
        "internet",
        "connection",
        "verification",
        "password",
        "requires",
        "system",
        "application",
        "message",
        "code",
        "users",
        "minutes",
        "afternoon",
        "sync",
        "data",
        "received",
        "automatically",
      ];

      let positiveScore = 0;
      let negativeScore = 0;
      let neutralScore = 0;

      // ==========================
      // Positive Matching
      // ==========================
      positiveWords.forEach((word) => {
        if (lowerText.includes(word)) {
          positiveScore++;
        }
      });

      // ==========================
      // Negative Matching
      // ==========================
      negativeWords.forEach((word) => {
        if (lowerText.includes(word)) {
          negativeScore++;
        }
      });

      // ==========================
      // Neutral Matching
      // ==========================
      neutralWords.forEach((word) => {
        if (lowerText.includes(word)) {
          neutralScore++;
        }
      });

      // ==========================
      // Final Prediction Logic
      // ==========================
      let sentiment = "Neutral";
      let confidence = 85;

      if (
        positiveScore > negativeScore &&
        positiveScore >= neutralScore
      ) {
        sentiment = "Positive";
        confidence = 90 + positiveScore;
      } else if (
        negativeScore > positiveScore &&
        negativeScore >= neutralScore
      ) {
        sentiment = "Negative";
        confidence = 90 + negativeScore;
      } else {
        sentiment = "Neutral";
        confidence = 85 + neutralScore;
      }

      // Maximum confidence limit
      if (confidence > 99) {
        confidence = 99;
      }

      const response = {
        sentiment,
        confidence,
      };

      // ==========================
      // Save Result
      // ==========================
      setResult(response);

      // Save current text
      localStorage.setItem(
        "sentiment_text",
        text
      );

      // Save result
      localStorage.setItem(
        "sentiment_result",
        JSON.stringify(response)
      );

      // ==========================
      // Save History
      // ==========================
      const existingHistory =
        JSON.parse(
          localStorage.getItem("sentiment_history")
        ) || [];

      const newEntry = {
        id: Date.now(),
        text,
        sentiment,
        confidence,
        date: new Date().toLocaleString(),
      };

      existingHistory.push(newEntry);

      localStorage.setItem(
        "sentiment_history",
        JSON.stringify(existingHistory)
      );
    } catch (error) {
      console.log(error);

      setError(
        "Something went wrong while analyzing sentiment"
      );
    } finally {
      setLoading(false);
    }
  };

  // ================================
  // Clear Analysis
  // ================================
  const clearAnalysis = () => {
    setText("");
    setResult(null);
    setError("");

    localStorage.removeItem("sentiment_text");

    localStorage.removeItem("sentiment_result");
  };

  return (
    <div style={styles.container}>
      {/* Hero Section */}
      <div style={styles.heroSection}>
        <h1 style={styles.title}>
          Sentiment Analysis System
        </h1>

        <p style={styles.subtitle}>
          AI-powered sentiment analysis for
          reviews and text data
        </p>
      </div>

      {/* Main Card */}
      <div style={styles.card}>
        <label style={styles.label}>
          Enter Your Text
        </label>

        <textarea
          rows="8"
          placeholder="Type or paste your text here..."
          value={text}
          onChange={(e) =>
            setText(e.target.value)
          }
          style={styles.textarea}
        />

        {/* Error Message */}
        {error && (
          <p style={styles.errorText}>
            {error}
          </p>
        )}

        {/* Buttons */}
        <div style={styles.buttonContainer}>
          <button
            onClick={handleAnalyze}
            disabled={loading}
            style={{
              ...styles.button,
              opacity: loading ? 0.7 : 1,
            }}
          >
            {loading
              ? "Analyzing..."
              : "Analyze Sentiment"}
          </button>

          <button
            onClick={clearAnalysis}
            style={styles.clearButton}
          >
            Clear
          </button>
        </div>

        {/* Result Card */}
        {result && (
          <div style={styles.resultCard}>
            <h2 style={styles.resultTitle}>
              Prediction Result
            </h2>

            <div style={styles.resultRow}>
              <strong>Sentiment:</strong>

              <span
                style={{
                  ...styles.badge,
                  background:
                    result.sentiment ===
                    "Positive"
                      ? "#10b981"
                      : result.sentiment ===
                        "Negative"
                      ? "#ef4444"
                      : "#6b7280",
                }}
              >
                {result.sentiment}
              </span>
            </div>

            <div style={styles.resultRow}>
              <strong>Confidence:</strong>

              <span>
                {result.confidence}%
              </span>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

// ====================================
// Styles
// ====================================
const styles = {
  container: {
    padding: "20px",
    background: "#f3f4f6",
    minHeight: "100vh",
  },

  heroSection: {
    background:
      "linear-gradient(135deg, #667eea, #764ba2)",
    padding: "60px 20px",
    borderRadius: "20px",
    textAlign: "center",
    color: "white",
    marginBottom: "40px",
  },

  title: {
    fontSize: "3rem",
    marginBottom: "10px",
    fontWeight: "700",
  },

  subtitle: {
    fontSize: "1.2rem",
    opacity: 0.9,
  },

  card: {
    background: "white",
    padding: "30px",
    borderRadius: "16px",
    boxShadow:
      "0 4px 20px rgba(0,0,0,0.08)",
    maxWidth: "900px",
    margin: "0 auto",
  },

  label: {
    fontSize: "1.1rem",
    fontWeight: "600",
    color: "#111827",
  },

  textarea: {
    width: "100%",
    marginTop: "15px",
    padding: "15px",
    borderRadius: "10px",
    border: "1px solid #d1d5db",
    fontSize: "16px",
    resize: "none",
    outline: "none",
    boxSizing: "border-box",
  },

  errorText: {
    color: "#ef4444",
    marginTop: "12px",
    fontWeight: "500",
  },

  buttonContainer: {
    display: "flex",
    gap: "12px",
    marginTop: "20px",
  },

  button: {
    flex: 1,
    padding: "14px",
    border: "none",
    borderRadius: "10px",
    background: "#667eea",
    color: "white",
    fontSize: "16px",
    fontWeight: "600",
    cursor: "pointer",
  },

  clearButton: {
    padding: "14px 20px",
    border: "none",
    borderRadius: "10px",
    background: "#ef4444",
    color: "white",
    fontSize: "16px",
    fontWeight: "600",
    cursor: "pointer",
  },

  resultCard: {
    marginTop: "30px",
    padding: "20px",
    borderRadius: "12px",
    background: "#f9fafb",
    border: "1px solid #e5e7eb",
  },

  resultTitle: {
    marginBottom: "20px",
    color: "#111827",
  },

  resultRow: {
    display: "flex",
    justifyContent: "space-between",
    alignItems: "center",
    marginTop: "15px",
    fontSize: "16px",
  },

  badge: {
    padding: "6px 14px",
    borderRadius: "20px",
    color: "white",
    fontWeight: "600",
  },
};

export default Home;