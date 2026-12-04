// The address of the FinMate backend server.
// To use a different server, set VITE_API_URL when starting the frontend.
export const API_URL =
    import.meta.env.VITE_API_URL ?? "http://127.0.0.1:8000";