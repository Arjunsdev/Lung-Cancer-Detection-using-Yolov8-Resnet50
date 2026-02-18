import React, { useState } from 'react';
import { User, Calendar } from 'lucide-react';

const PatientEntry = ({ onNext }) => {
    const [name, setName] = useState('');
    const [age, setAge] = useState('');

    const handleSubmit = (e) => {
        e.preventDefault();
        if (name && age) {
            onNext({ name, age });
        }
    };

    return (
        <div className="flex items-center justify-center h-[80vh]">
            <div className="bg-panel p-8 rounded-xl shadow-2xl border border-gray-800 w-full max-w-md">
                <h2 className="text-2xl font-bold mb-6 text-center text-accent">New Study Entry</h2>

                <form onSubmit={handleSubmit} className="space-y-6">
                    <div>
                        <label className="block text-sm text-secondary mb-2">Patient Name</label>
                        <div className="relative">
                            <User className="absolute left-3 top-3 text-secondary w-5 h-5" />
                            <input
                                type="text"
                                value={name}
                                onChange={(e) => setName(e.target.value)}
                                className="w-full bg-background border border-gray-700 rounded-lg py-3 pl-10 pr-4 text-text focus:outline-none focus:border-accent focus:ring-1 focus:ring-accent transition-colors"
                                placeholder="e.g. John Doe"
                                required
                            />
                        </div>
                    </div>

                    <div>
                        <label className="block text-sm text-secondary mb-2">Age</label>
                        <div className="relative">
                            <Calendar className="absolute left-3 top-3 text-secondary w-5 h-5" />
                            <input
                                type="number"
                                value={age}
                                onChange={(e) => setAge(e.target.value)}
                                className="w-full bg-background border border-gray-700 rounded-lg py-3 pl-10 pr-4 text-text focus:outline-none focus:border-accent focus:ring-1 focus:ring-accent transition-colors"
                                placeholder="Years"
                                min="0"
                                max="120"
                                required
                            />
                        </div>
                    </div>

                    <div className="pt-4">
                        <div className="text-xs text-secondary mb-4 bg-gray-900/50 p-3 rounded">
                            <strong>Start New Scan:</strong> Entering details initiates a new study session. Previous history will be automatically linked if name matches.
                        </div>
                        <button
                            type="submit"
                            className="w-full bg-accent hover:bg-cyan-500 text-black font-bold py-3 rounded-lg transition-transform active:scale-95"
                        >
                            Start Analysis Workflow
                        </button>
                    </div>
                </form>
            </div>
        </div>
    );
};

export default PatientEntry;
