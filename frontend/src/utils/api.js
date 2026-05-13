import axios from "axios";

const API = axios.create({ baseURL: "http://localhost:8000" });

export const sendMessage = (message, lat, lon) =>
  API.post("/api/chat", { message, lat, lon });

export const getFamily = () => API.get("/api/family");
export const addFamilyMember = (data) => API.post("/api/family/member", data);
export const deleteFamilyMember = (id) =>
  API.delete(`/api/family/member/${id}`);
export const addEmergencyContact = (data) =>
  API.post("/api/family/contact", data);
export const deleteEmergencyContact = (id) =>
  API.delete(`/api/family/contact/${id}`);

export const getBag = () => API.get("/api/bag");
export const addBagItem = (data) => API.post("/api/bag/item", data);
export const updateBagItem = (id, data) =>
  API.put(`/api/bag/item/${id}`, data);
export const deleteBagItem = (id) => API.delete(`/api/bag/item/${id}`);
export const toggleBagItemAvailable = (id, available) =>
  API.put(`/api/bag/item/${id}/available?available=${available}`);

export const getEarthquakes = (hours = 24) =>
  API.get(`/api/earthquakes?hours=${hours}`);
export const getRiskScore = (lat, lon) =>
  API.get(`/api/risk?lat=${lat}&lon=${lon}`);
export const getEmergencyPoints = (lat, lon) =>
  API.get(`/api/emergency-points?lat=${lat}&lon=${lon}`);
export const generatePlan = (lat, lon) =>
  API.post("/api/generate-plan", { lat, lon });
export const getRandomDrill = () => API.get("/api/drill/random");
export const evaluateDrill = (data) => API.post("/api/drill/evaluate", data);
export const getCalculation = () => API.get("/api/calculate");

export const connectSSE = (
  message,
  lat,
  lon,
  onThinking,
  onResponse,
  onError
) => {
  const params = new URLSearchParams({ message });
  if (lat) params.append("lat", lat);
  if (lon) params.append("lon", lon);

  const evtSource = new EventSource(
    `http://localhost:8000/api/chat/stream?${params}`
  );

  evtSource.addEventListener("thinking", (e) =>
    onThinking(JSON.parse(e.data))
  );

  evtSource.addEventListener("response", (e) => {
    onResponse(JSON.parse(e.data));
    evtSource.close();
  });

  evtSource.onerror = (e) => {
    onError(e);
    evtSource.close();
  };

  return evtSource;
};
