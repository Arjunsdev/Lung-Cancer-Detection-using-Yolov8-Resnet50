import React, { useState } from 'react';
import Header from './components/Header';
import PatientEntry from './components/PatientEntry';
import Dashboard from './components/Dashboard';

function App() {
  const [patient, setPatient] = useState(null);

  const handlePatientEntry = (data) => {
    setPatient(data);
  };

  const handleReset = () => {
    setPatient(null);
  };

  return (
    <div className="min-h-screen bg-background text-text font-sans">
      <Header />

      <main className="container mx-auto px-4 py-8">
        {!patient ? (
          <PatientEntry onNext={handlePatientEntry} />
        ) : (
          <Dashboard patient={patient} onReset={handleReset} />
        )}
      </main>
    </div>
  );
}

export default App;
