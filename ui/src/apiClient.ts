import axios from 'axios';

// The base URL for our backend API, running on port 6001
const API_BASE_URL = 'http://localhost:6001/api/v1';

// Create an axios instance with the base URL pre-configured
const apiClient = axios.create({
  baseURL: API_BASE_URL,
});

// Define the structure of the response we expect from the /mark-file endpoint
export interface MarkingResult {
  source_file_path: string;
  marked_file_path: string;
  // We can add more details from the full response if needed later
}

// Add this interface to define the structure of a correction
export interface Correction {
  worksheet_name: string;
  ai_action: string;
  human_correction: string;
}

/**
 * Calls the backend to start the AI cell marking process.
 * @param filePath The in-container path to the source Excel file.
 * @returns A promise that resolves with the marking result.
 */
export const markExcelFile = async (filePath: string): Promise<MarkingResult> => {
  try {
    const response = await apiClient.post('/actions/mark-file', {
      file_path: filePath,
    });
    return response.data;
  } catch (error) {
    // Log the error and re-throw it for the component to handle
    console.error("Error calling mark-file API:", error);
    throw error;
  }
};

/**
 * Sends a correction to the backend to be stored in the AI's memory.
 * @param correction The correction object.
 */
export const submitCorrection = async (correction: Correction): Promise<void> => {
  try {
    await apiClient.post('/corrections', correction);
  } catch (error) {
    console.error("Error submitting correction:", error);
    throw error;
  }
};