import React, { useState, useEffect } from 'react';
import { Copy, Download, Check } from 'lucide-react';

const YAMLViewer = ({ getCurrentYAML }) => {
  const [yamlContent, setYamlContent] = useState('');
  const [copied, setCopied] = useState(false);

  useEffect(() => {
    const yaml = getCurrentYAML();
    setYamlContent(yaml);
  }, [getCurrentYAML]);

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(yamlContent);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch (err) {
      console.error('Failed to copy:', err);
    }
  };

  const handleDownload = () => {
    const blob = new Blob([yamlContent], { type: 'text/yaml' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'strategy.yaml';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  };

  return (
    <div className="flex-1 flex flex-col bg-gray-900 overflow-hidden">
      <div className="bg-gray-800 border-b border-gray-700 px-6 py-3 flex items-center justify-between">
        <h3 className="text-sm font-semibold text-gray-200">YAML Configuration</h3>
        <div className="flex space-x-2">
          <button
            onClick={handleCopy}
            className="px-3 py-1.5 text-sm font-medium text-gray-300 bg-gray-700 rounded-md hover:bg-gray-600 flex items-center"
          >
            {copied ? (
              <>
                <Check className="w-4 h-4 mr-1" />
                Copied!
              </>
            ) : (
              <>
                <Copy className="w-4 h-4 mr-1" />
                Copy
              </>
            )}
          </button>
          <button
            onClick={handleDownload}
            className="px-3 py-1.5 text-sm font-medium text-gray-300 bg-gray-700 rounded-md hover:bg-gray-600 flex items-center"
          >
            <Download className="w-4 h-4 mr-1" />
            Download
          </button>
        </div>
      </div>

      <div className="flex-1 overflow-auto p-6">
        <pre className="text-sm text-gray-300 font-mono">
          <code>{yamlContent}</code>
        </pre>
      </div>
    </div>
  );
};

export default YAMLViewer;
