import React, { useState } from 'react';
import { analyzeScan, getReportUrl } from '../api';
import { UploadCloud, FileText, AlertTriangle, CheckCircle, TrendingUp, Layers, Download } from 'lucide-react';

const Dashboard = ({ patient, onReset }) => {
    const [file, setFile] = useState(null);
    const [preview, setPreview] = useState(null);
    const [loading, setLoading] = useState(false);
    const [result, setResult] = useState(null);
    const [error, setError] = useState(null);

    const handleFileChange = (e) => {
        const selectedFile = e.target.files[0];
        if (selectedFile) {
            setFile(selectedFile);
            // For images, we can show preview directly. For DICOM, we might need waiting for backend or a dedicated DICOM parser on frontend.
            // Assuming for now user might upload PNG/JPG for quick test or the backend handles preview return.
            // If it's a real DICOM, standard img tag won't work on raw file. We'll use the backend returned image.
            // But for UI feedback, let's show file name.
        }
    };

    const handleAnalyze = async () => {
        if (!file) return;

        setLoading(true);
        setError(null);

        const formData = new FormData();
        formData.append('name', patient.name);
        formData.append('age', patient.age);
        formData.append('file', file);

        try {
            const response = await analyzeScan(formData);
            setResult(response.data);
        } catch (err) {
            console.error(err);
            setError("Analysis failed. Please ensure Backend is running.");
        } finally {
            setLoading(false);
        }
    };

    const getMalignancyColor = (prob) => {
        if (prob > 0.7) return 'text-red-500';
        if (prob > 0.4) return 'text-yellow-500';
        return 'text-green-500';
    };

    return (
        <div className="max-w-7xl mx-auto p-6 space-y-6">

            {/* Top Info Bar */}
            <div className="bg-panel p-4 rounded-lg border border-gray-800 flex justify-between items-center">
                <div>
                    <h2 className="text-xl font-bold text-white">{patient.name}</h2>
                    <p className="text-secondary text-sm">Age: {patient.age} | Study Date: {new Date().toLocaleDateString()}</p>
                </div>
                <button onClick={onReset} className="text-sm text-secondary hover:text-white underline">
                    New Patient
                </button>
            </div>

            {/* Main Content Grid */}
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">

                {/* Left Col: Upload & Input */}
                <div className="space-y-6">
                    <div className="bg-panel p-6 rounded-xl border border-gray-800">
                        <h3 className="text-lg font-bold mb-4 flex items-center text-accent">
                            <UploadCloud className="w-5 h-5 mr-2" /> Upload Scan
                        </h3>

                        <div className="border-2 border-dashed border-gray-700 rounded-lg p-8 text-center hover:border-accent transition-colors">
                            <input
                                type="file"
                                id="scanUpload"
                                className="hidden"
                                onChange={handleFileChange}
                            />
                            <label htmlFor="scanUpload" className="cursor-pointer block">
                                <div className="flex flex-col items-center">
                                    <Layers className="w-10 h-10 text-secondary mb-3" />
                                    <span className="text-text font-medium bg-gray-800 px-4 py-2 rounded-md hover:bg-gray-700 transition">Select DICOM / Image</span>
                                </div>
                            </label>
                            {file && (
                                <div className="mt-4 text-sm text-green-400">
                                    Selected: {file.name}
                                </div>
                            )}
                        </div>

                        <button
                            onClick={handleAnalyze}
                            disabled={!file || loading}
                            className={`w-full mt-6 py-3 rounded-lg font-bold transition-all ${!file || loading
                                ? 'bg-gray-700 text-gray-400 cursor-not-allowed'
                                : 'bg-accent hover:bg-cyan-500 text-black shadow-lg hover:shadow-cyan-500/20'
                                }`}
                        >
                            {loading ? 'Processing via AI Pipeline...' : 'Run Analysis'}
                        </button>

                        {error && <div className="mt-4 p-3 bg-red-900/30 text-red-200 text-sm rounded border border-red-800">{error}</div>}
                    </div>

                    {/* Guidelines */}
                    <div className="bg-panel p-5 rounded-xl border border-gray-800 text-sm text-secondary">
                        <h4 className="font-bold text-white mb-2 flex items-center"><AlertTriangle className="w-4 h-4 mr-2" /> Protocols</h4>
                        <ul className="list-disc list-inside space-y-1">
                            <li>Ensure Lung Window setting if pre-processed.</li>
                            <li>Supported formats: .dcm, .png (test).</li>
                            <li>Verify patient identity before finalizing.</li>
                        </ul>
                    </div>
                </div>

                {/* Center Col: Visualization */}
                <div className="lg:col-span-2">
                    {result ? (
                        <div className="space-y-6 animate-in fade-in zoom-in duration-500">

                            {/* Metrics Cards */}
                            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                                <div className="bg-panel p-4 rounded-lg border border-gray-700 col-span-2">
                                    <div className="text-secondary text-xs uppercase font-bold">Histological Type</div>
                                    <div className={`text-xl font-bold mt-1 ${result.analysis.nodules_detected && result.analysis.classification !== 'Benign' ? 'text-red-400' : 'text-green-400'}`}>
                                        {result.analysis.nodules_detected ? result.analysis.classification : "No Nodule"}
                                    </div>
                                    {result.analysis.nodules_detected && (
                                        <div className="text-xs text-secondary mt-1">
                                            Histopathological confirmation recommended
                                        </div>
                                    )}
                                </div>
                                <div className="bg-panel p-4 rounded-lg border border-gray-700">
                                    <div className="text-secondary text-xs uppercase font-bold">Subtype Confidence</div>
                                    <div className="text-xl font-bold mt-1 text-white">
                                        {result.analysis.malignancy_prob ? (result.analysis.malignancy_prob * 100).toFixed(1) + '%' : "N/A"}
                                    </div>
                                </div>
                                <div className="bg-panel p-4 rounded-lg border border-gray-700">
                                    <div className="text-secondary text-xs uppercase font-bold">Detection Confidence</div>
                                    <div className="text-xl font-bold mt-1 text-white">
                                        {result.analysis.confidence ? (result.analysis.confidence * 100).toFixed(1) + '%' : "N/A"}
                                    </div>
                                </div>
                                <div className="bg-panel p-4 rounded-lg border border-gray-700">
                                    <div className="text-secondary text-xs uppercase font-bold">Tumor Size</div>
                                    <div className="text-xl font-bold mt-1 text-white">
                                        {result.analysis.tumor_size} <span className="text-sm text-secondary">px</span>
                                    </div>
                                </div>
                                <div className="bg-panel p-4 rounded-lg border border-gray-700">
                                    <div className="text-secondary text-xs uppercase font-bold">Growth</div>
                                    <div className={`text-xl font-bold mt-1 flex items-center ${result.analysis.growth_percentage > 0 ? 'text-red-400' : 'text-secondary'}`}>
                                        <TrendingUp className="w-4 h-4 mr-1" />
                                        {result.analysis.growth_percentage}%
                                    </div>
                                </div>
                            </div>
                            {/* Images */}
                            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                                <div className="bg-panel p-2 rounded-lg border border-gray-800">
                                    <div className="text-xs text-secondary mb-2 text-center uppercase tracking-wider">Detection Overlay</div>
                                    <img
                                        src={`http://localhost:8000/${result.analysis.image_path}`}
                                        alt="Detection"
                                        className="w-full h-64 object-contain bg-black rounded"
                                    />
                                </div>
                                <div className="bg-panel p-2 rounded-lg border border-gray-800">
                                    <div className="text-xs text-secondary mb-2 text-center uppercase tracking-wider">Grad-CAM Heatmap</div>
                                    <img
                                        src={`http://localhost:8000/${result.analysis.gradcam_path}`}
                                        alt="Grad-CAM"
                                        className="w-full h-64 object-contain bg-black rounded"
                                    />
                                </div>
                            </div>

                            {/* Report Action */}
                            <div className="flex justify-end pt-4">
                                <a
                                    href={getReportUrl(result.study_id)}
                                    target="_blank"
                                    rel="noopener noreferrer"
                                    className="flex items-center space-x-2 bg-indigo-600 hover:bg-indigo-500 text-white px-6 py-3 rounded-lg font-bold transition-colors"
                                >
                                    <Download className="w-5 h-5" />
                                    <span>Download Full Radiology Report</span>
                                </a>
                            </div>

                        </div>
                    ) : (
                        <div className="h-full bg-panel rounded-xl border border-gray-800 border-dashed flex items-center justify-center text-secondary min-h-[400px]">
                            <div className="text-center">
                                <ActivityMonitor />
                                <p className="mt-4">Waiting for scan data...</p>
                            </div>
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
};

const ActivityMonitor = () => (
    <div className="flex space-x-1 items-end h-8 justify-center">
        <div className="w-2 h-4 bg-gray-700 animate-pulse"></div>
        <div className="w-2 h-8 bg-gray-600 animate-pulse delay-75"></div>
        <div className="w-2 h-6 bg-gray-700 animate-pulse delay-150"></div>
    </div>
);

export default Dashboard;
