import React, { useState } from 'react';
import { markExcelFile, MarkingResult } from './apiClient';
import { ReviewCard } from './ReviewCard';
import './App.css'; // We'll keep the basic styling for now

function App() {
  // State to manage the UI's status
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<MarkingResult | null>(null);

  // Hardcoded file path for this milestone. In the future, this will be dynamic.
  const sourceFilePath = "/home/app/data/source_files/march_report.xlsx";

  const handleMarkFileClick = async () => {
    setIsLoading(true);
    setError(null);
    setResult(null);

    try {
      const data = await markExcelFile(sourceFilePath);
      setResult(data);
    } catch (err) {
      setError("An error occurred while processing the file. Please check the console for details.");
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="App">
      <header className="App-header">
        <h1>OCM AI Co-Pilot</h1>
        <p>Milestone 4: The Review UI - "Closing the Loop"</p>

        <div className="card">
          <p>
            Click the button to start the AI analysis for the file: <br />
            <code>{sourceFilePath}</code>
          </p>
          <button onClick={handleMarkFileClick} disabled={isLoading}>
            {isLoading ? 'Processing...' : 'Generate AI Markings'}
          </button>
        </div>

        {error && (
          <div className="card error">
            <h3>Error</h3>
            <p>{error}</p>
          </div>
        )}

        {result && <ReviewCard result={result} />}
      </header>
    </div>
  );
}

export default App;
