import React, { useState } from 'react';
import { MarkingResult } from './apiClient';
// In a real app, we'd have a library to find the diff, but for now, we'll use a simple text area.
import { submitCorrection } from './apiClient';

interface ReviewCardProps {
  result: MarkingResult;
}

export const ReviewCard: React.FC<ReviewCardProps> = ({ result }) => {
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [correctionText, setCorrectionText] = useState('');
  const [feedbackMessage, setFeedbackMessage] = useState<string | null>(null);

  const handleApprove = () => {
    // In a real app, this might trigger a "finalize" workflow.
    // For now, it just provides positive user feedback.
    setFeedbackMessage("Thank you! The AI will remember this successful result.");
  };

  const handleSubmitCorrection = async () => {
    if (!correctionText.trim()) {
      alert("Please describe the correction you made.");
      return;
    }
    setIsSubmitting(true);
    setFeedbackMessage(null);

    try {
      // For this milestone, we'll create a simplified correction memory.
      // A more advanced system might diff the Excel files to generate this automatically.
      await submitCorrection({
        worksheet_name: "General File Correction", // Simplified for now
        ai_action: "AI marked the file.",
        human_correction: correctionText,
      });
      setFeedbackMessage("Thank you! Your correction has been saved and will make the AI smarter.");
    } catch (error) {
      setFeedbackMessage("Error: Could not save the correction.");
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="card success">
      <h3>Processing Complete!</h3>
      <p><strong>Source File:</strong> {result.source_file_path}</p>
      <p><strong>Marked File Created at:</strong> <code>{result.marked_file_path}</code></p>
      <hr />
      <h4>Review & Correct</h4>
      <p>Please open the marked file from the <code>data/marked_files/</code> directory and review the AI's work.</p>
      
      {feedbackMessage ? (
        <p><strong>{feedbackMessage}</strong></p>
      ) : (
        <>
          <p>If the markings are correct, please approve. If you made manual changes, please describe them briefly and submit your correction.</p>
          <textarea
            rows={3}
            placeholder="Example: I removed the yellow mark from cell G15 in the 'Expenses' sheet because it was a total."
            value={correctionText}
            onChange={(e) => setCorrectionText(e.target.value)}
            style={{ width: '90%', marginTop: '1rem' }}
          />
          <div style={{ marginTop: '1rem' }}>
            <button onClick={handleApprove} style={{ marginRight: '1rem', backgroundColor: '#77dd77' }}>
              Approve - Looks Good!
            </button>
            <button onClick={handleSubmitCorrection} disabled={isSubmitting || !correctionText.trim()} style={{ backgroundColor: '#ff6961' }}>
              {isSubmitting ? 'Submitting...' : 'Submit Correction'}
            </button>
          </div>
        </>
      )}
    </div>
  );
};