import React from "react";
import { BrowserRouter as Router, Routes, Route } from "react-router-dom";

import Navbar from "./components/Navbar";

import Home from "./pages/Home/Home";
import Dashboard from "./pages/Dashboard/Dashboard";
import History from "./pages/History/History";

function App() {
  return (
    <Router>
      <div className="app-container">
        {/* Navigation Bar */}
        <Navbar />

        {/* Main Content */}
        <main className="main-content">
          <Routes>
            {/* Home Page */}
            <Route path="/" element={<Home />} />

            {/* Analytics Dashboard */}
            <Route path="/dashboard" element={<Dashboard />} />

            {/* Sentiment Prediction History */}
            <Route path="/history" element={<History />} />

            {/* Fallback Route */}
            <Route
              path="*"
              element={
                <div style={styles.notFound}>
                  <h1>404</h1>
                  <p>Page Not Found</p>
                </div>
              }
            />
          </Routes>
        </main>
      </div>
    </Router>
  );
}

const styles = {
  notFound: {
    textAlign: "center",
    marginTop: "50px",
  },
};

export default App;