import React from 'react';
import { Activity, ShieldCheck } from 'lucide-react';

const Header = () => {
    return (
        <header className="bg-panel border-b border-gray-800 p-4 shadow-lg flex items-center justify-between sticky top-0 z-50">
            <div className="flex items-center space-x-3">
                <Activity className="text-accent w-8 h-8" />
                <h1 className="text-xl font-bold tracking-wider uppercase text-text">
                    Lung<span className="text-accent">AI</span> Workstation
                </h1>
            </div>

            <div className="flex items-center space-x-4">
                <div className="flex items-center space-x-2 text-sm text-secondary bg-background px-3 py-1 rounded-full border border-gray-800">
                    <ShieldCheck className="w-4 h-4 text-green-500" />
                    <span>Clinical Decision Support Tool</span>
                </div>
            </div>
        </header>
    );
};

export default Header;
