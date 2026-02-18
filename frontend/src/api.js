import axios from 'axios';

const api = axios.create({
    baseURL: 'http://localhost:8000',
    headers: {
        'Content-Type': 'application/json',
    },
});

export const analyzeScan = async (formData) => {
    return await api.post('/analyze', formData, {
        headers: {
            'Content-Type': 'multipart/form-data',
        },
    });
};

export const getHistory = async (patientName) => {
    return await api.get(`/history/${patientName}`);
};

export const getReportUrl = (studyId) => {
    return `http://localhost:8000/report/${studyId}`;
};

export default api;
