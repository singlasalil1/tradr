import React, { useState, useEffect } from 'react';
import { Plus, Trash2, Save, ChevronDown, ChevronRight, X, Settings, Play, Pause, Clock, Target, LogIn, LogOut, TrendingUp, Activity, FileCode, Layout, Layers } from 'lucide-react';
import StrategyHeader from './components/StrategyHeader';
import StrategyStepper from './components/StrategyStepper';
import InstrumentSelection from './components/InstrumentSelection';
import EntryConditions from './components/EntryConditions';
import ExitConditions from './components/ExitConditions';
import RiskManagement from './components/RiskManagement';
import IndicatorsPanel from './components/IndicatorsPanel';
import StrategyPreview from './components/StrategyPreview';
import YAMLViewer from './components/YAMLViewer';
import { useStrategyState } from './hooks/useStrategyState';
import { useIndicators } from './hooks/useIndicators';
import { generateOptionsStrategyYAML } from './utils/yamlGenerator';

const OptionsStrategyBuilder = ({ initialStrategy = null, onSave, onCancel }) => {
  const [currentStep, setCurrentStep] = useState(1);
  const [strategyName, setStrategyName] = useState(initialStrategy?.name || 'New Strategy');
  const [rightPanelView, setRightPanelView] = useState('indicators');
  const [showYAML, setShowYAML] = useState(false);
  
  // Use custom hooks for state management
  const {
    selectedSpots,
    selectedOptions,
    entryConditions,
    exitConditions,
    goZone,
    riskParams,
    setGoZone,
    addSpot,
    removeSpot,
    addOption,
    removeOption,
    addEntryConditionGroup,
    removeEntryConditionGroup,
    addEntryCondition,
    updateEntryCondition,
    removeEntryCondition,
    updateEntryGroupLogic,
    addExitConditionGroup,
    removeExitConditionGroup,
    addExitCondition,
    updateExitCondition,
    removeExitCondition,
    updateExitGroupLogic,
    updateRiskParam
  } = useStrategyState(initialStrategy);

  const {
    indicators,
    indicatorsByCategory,
    availableIndicators,
    isLoading,
    error,
    addIndicator,
    removeIndicator,
    toggleIndicator,
    updateIndicatorParam,
    updateIndicatorDisplayName
  } = useIndicators();

  const handleSave = () => {
    const strategy = {
      name: strategyName,
      selectedSpots,
      selectedOptions,
      entryConditions,
      exitConditions,
      goZone,
      riskParams,
      indicators: indicators.map(ind => ({
        name: ind.name,
        code: ind.code,
        displayName: ind.displayName,
        params: ind.params
      }))
    };

    const yamlConfig = generateOptionsStrategyYAML(strategy);
    onSave({ ...strategy, yaml: yamlConfig });
  };

  return (
    <div className="h-full flex flex-col bg-gray-50">
      <StrategyHeader 
        strategyName={strategyName}
        onStrategyNameChange={setStrategyName}
        onSave={handleSave}
        onCancel={onCancel}
        showYAML={showYAML}
        onToggleYAML={() => setShowYAML(!showYAML)}
      />
      
      {!showYAML ? (
        <div className="flex-1 flex overflow-hidden">
          {/* Main Content */}
          <div className="flex-1 flex flex-col overflow-hidden">
            <StrategyStepper 
              currentStep={currentStep}
              onStepChange={setCurrentStep}
            />
            
            <div className="flex-1 overflow-auto p-6">
              {currentStep === 1 && (
                <InstrumentSelection
                  selectedSpots={selectedSpots}
                  selectedOptions={selectedOptions}
                  addSpot={addSpot}
                  removeSpot={removeSpot}
                  addOption={addOption}
                  removeOption={removeOption}
                />
              )}

              {currentStep === 2 && (
                <EntryConditions
                  entryConditions={entryConditions}
                  addEntryConditionGroup={addEntryConditionGroup}
                  removeEntryConditionGroup={removeEntryConditionGroup}
                  addEntryCondition={addEntryCondition}
                  removeEntryCondition={removeEntryCondition}
                  updateEntryCondition={updateEntryCondition}
                  updateEntryGroupLogic={updateEntryGroupLogic}
                  availableIndicators={indicators}
                  selectedInstruments={[...selectedSpots, ...selectedOptions.map(opt => `${opt.spot}_${opt.strike}_${opt.type}`)]}
                />
              )}

              {currentStep === 3 && (
                <ExitConditions
                  exitConditions={exitConditions}
                  addExitConditionGroup={addExitConditionGroup}
                  removeExitConditionGroup={removeExitConditionGroup}
                  addExitCondition={addExitCondition}
                  removeExitCondition={removeExitCondition}
                  updateExitCondition={updateExitCondition}
                  updateExitGroupLogic={updateExitGroupLogic}
                  availableIndicators={indicators}
                  selectedInstruments={[...selectedSpots, ...selectedOptions.map(opt => `${opt.spot}_${opt.strike}_${opt.type}`)]}
                />
              )}

              {currentStep === 4 && (
                <RiskManagement
                  riskParams={riskParams}
                  updateRiskParam={updateRiskParam}
                />
              )}
            </div>
          </div>
          
          {/* Right Panel */}
          <div className="w-80 border-l border-gray-200 bg-white flex flex-col">
            <div className="border-b border-gray-200 p-4 flex space-x-2">
              <button 
                className={`px-3 py-1.5 text-sm font-medium rounded-md ${
                  rightPanelView === 'indicators' 
                    ? 'bg-blue-100 text-blue-700' 
                    : 'text-gray-600 hover:bg-gray-100'
                }`}
                onClick={() => setRightPanelView('indicators')}
              >
                <Activity className="w-4 h-4 inline mr-2" />
                Indicators
              </button>
              <button 
                className={`px-3 py-1.5 text-sm font-medium rounded-md ${
                  rightPanelView === 'info' 
                    ? 'bg-blue-100 text-blue-700' 
                    : 'text-gray-600 hover:bg-gray-100'
                }`}
                onClick={() => setRightPanelView('info')}
              >
                <FileCode className="w-4 h-4 inline mr-2" />
                Info
              </button>
            </div>
            
            <div className="p-6 space-y-6 overflow-auto flex-1">
              {rightPanelView === 'indicators' && (
                <IndicatorsPanel
                  indicators={indicators}
                  indicatorsByCategory={indicatorsByCategory}
                  availableIndicators={availableIndicators}
                  addIndicator={addIndicator}
                  removeIndicator={removeIndicator}
                  toggleIndicator={toggleIndicator}
                  updateIndicatorParam={updateIndicatorParam}
                  updateIndicatorDisplayName={updateIndicatorDisplayName}
                />
              )}
              
              {rightPanelView === 'info' && initialStrategy?.strategyExplanation && (
                <StrategyPreview strategyExplanation={initialStrategy.strategyExplanation} />
              )}
            </div>
          </div>
        </div>
      ) : (
        <YAMLViewer
          getCurrentYAML={() => generateOptionsStrategyYAML({
            name: strategyName,
            selectedSpots,
            selectedOptions,
            entryConditions,
            exitConditions,
            goZone,
            riskParams,
            indicators: indicators.map(ind => ({
              name: ind.name,
              code: ind.code,
              displayName: ind.displayName,
              params: ind.params
            }))
          })}
        />
      )}
    </div>
  );
};

export default OptionsStrategyBuilder;
