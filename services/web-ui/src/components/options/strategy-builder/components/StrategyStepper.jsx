import React from 'react';
import { Check } from 'lucide-react';

const steps = [
  { id: 1, name: 'Instruments', description: 'Select spots and options' },
  { id: 2, name: 'Entry Rules', description: 'Define entry conditions' },
  { id: 3, name: 'Exit Rules', description: 'Define exit conditions' },
  { id: 4, name: 'Risk Management', description: 'Set risk parameters' }
];

const StrategyStepper = ({ currentStep, onStepChange }) => {
  return (
    <div className="bg-white border-b border-gray-200 px-4 sm:px-6 py-4">
      <nav aria-label="Progress" className="w-full">
        <ol className="flex items-center justify-between w-full">
          {steps.map((step, stepIdx) => (
            <li
              key={step.id}
              className={`relative flex-1 ${stepIdx < steps.length - 1 ? 'pr-2 sm:pr-4' : ''}`}
            >
              <div className="flex items-center">
                <button
                  onClick={() => onStepChange(step.id)}
                  className={`relative flex h-8 w-8 items-center justify-center rounded-full ${
                    step.id < currentStep
                      ? 'bg-blue-600 hover:bg-blue-700'
                      : step.id === currentStep
                      ? 'border-2 border-blue-600 bg-white'
                      : 'border-2 border-gray-300 bg-white hover:border-gray-400'
                  } transition-colors`}
                >
                  {step.id < currentStep ? (
                    <Check className="h-5 w-5 text-white" />
                  ) : (
                    <span
                      className={`h-2.5 w-2.5 rounded-full ${
                        step.id === currentStep ? 'bg-blue-600' : 'bg-transparent'
                      }`}
                    />
                  )}
                </button>
                <div className="ml-2 sm:ml-4 text-center">
                  <div
                    className={`text-xs sm:text-sm font-medium whitespace-nowrap ${
                      step.id <= currentStep ? 'text-blue-600' : 'text-gray-500'
                    }`}
                  >
                    {step.name}
                  </div>
                  <div className="text-xs text-gray-500 hidden sm:block">{step.description}</div>
                </div>
              </div>
              {stepIdx < steps.length - 1 && (
                <div
                  className="absolute top-4 right-0 h-0.5 w-full -z-10"
                  aria-hidden="true"
                >
                  <div className={`h-full w-full ${step.id < currentStep ? 'bg-blue-600' : 'bg-gray-200'}`} />
                </div>
              )}
            </li>
          ))}
        </ol>
      </nav>
    </div>
  );
};

export default StrategyStepper;
