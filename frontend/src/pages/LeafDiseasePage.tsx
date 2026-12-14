
import React, { useState } from 'react';

interface Prediction {
  disease: string;
  confidence: number;
}

interface ApiResponse {
  predicted_disease: string;
  confidence: number;
  all_predictions: Prediction[];
  error?: string;
}

interface HistoryItem {
  id: number;
  fileName: string;
  predicted_disease: string;
  confidence: number;
  date: string;
}

const diseaseInfo: Record<string, {
  symptoms: string[];
  causes: string;
  prevention: string[];
  action: string;
}> = {
  Blast: {
    symptoms: [
      'Diamond-shaped lesions with grey or white centers.',
      'Brown or reddish borders on leaves.',
      'Severe infection may damage stems and necks.'
    ],
    causes: 'Caused by the fungus Magnaporthe oryzae. High humidity and favorable weather can increase infection.',
    prevention: [
      'Use resistant rice varieties.',
      'Avoid excessive nitrogen fertilizer.',
      'Maintain proper field drainage.',
      'Monitor crops regularly.'
    ],
    action: 'Remove severely infected plant parts where practical and consult an agricultural officer about suitable disease management.'
  },

  Narrow_Brown_Spot: {
    symptoms: [
      'Small narrow brown lesions on leaves.',
      'Lesions may become elongated.',
      'Leaves can turn yellow and dry.'
    ],
    causes: 'Associated with the fungus Cercospora janseana. Crop stress and favorable environmental conditions can increase severity.',
    prevention: [
      'Use healthy and suitable seeds.',
      'Maintain balanced fertilizer application.',
      'Remove infected crop residues.',
      'Monitor leaf symptoms regularly.'
    ],
    action: 'Check the field for similar symptoms and seek expert advice before applying any fungicide.'
  },

  Normal_Leaf: {
    symptoms: [
      'Leaves generally appear green and healthy.',
      'No obvious disease lesions detected.',
      'Normal leaf structure and color.'
    ],
    causes: 'The model classified this image as Normal Leaf. This does not guarantee that the plant is disease-free.',
    prevention: [
      'Maintain balanced soil nutrition.',
      'Use healthy seeds.',
      'Ensure proper irrigation.',
      'Inspect crops regularly.'
    ],
    action: 'Continue normal crop monitoring and check for new symptoms.'
  },

  Sheath_Blight: {
    symptoms: [
      'Oval or irregular lesions on leaf sheaths.',
      'Grey-green lesions with brown borders.',
      'Infection may spread to leaves.'
    ],
    causes: 'Caused by the fungus Rhizoctonia solani. Dense planting and high humidity may favor disease development.',
    prevention: [
      'Avoid excessive nitrogen fertilizer.',
      'Maintain proper plant spacing.',
      'Remove infected crop residues.',
      'Improve field ventilation.'
    ],
    action: 'Inspect neighboring plants and consult an agricultural expert for appropriate management.'
  },

  Tungro: {
    symptoms: [
      'Yellow or orange-yellow leaf discoloration.',
      'Stunted plant growth.',
      'Reduced tillering and smaller leaves.'
    ],
    causes: 'Rice tungro is caused by a combination of viruses transmitted by green leafhoppers.',
    prevention: [
      'Use resistant rice varieties.',
      'Control volunteer rice plants and weeds.',
      'Monitor green leafhopper populations.',
      'Follow recommended planting schedules.'
    ],
    action: 'Seek agricultural expert advice promptly and monitor for leafhopper activity.'
  }
};

export function LeafDiseasePage({ onBack }: { onBack: () => void }) {
  const [image, setImage] = useState<File | null>(null);
  const [preview, setPreview] = useState('');
  const [result, setResult] = useState<ApiResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const [history, setHistory] = useState<HistoryItem[]>(() => {
    try {
      return JSON.parse(
        localStorage.getItem('leafPredictionHistory') || '[]'
      );
    } catch {
      return [];
    }
  });

  const handleImageChange = (file?: File) => {
    if (!file) return;

    if (!file.type.startsWith('image/')) {
      setError('Please select a valid image.');
      return;
    }

    setImage(file);
    setPreview(URL.createObjectURL(file));
    setResult(null);
    setError('');
  };

  const handlePredict = async () => {
    if (!image) {
      setError('Please upload a rice leaf image first.');
      return;
    }

    setLoading(true);
    setError('');

    const formData = new FormData();
    formData.append('image', image);

    try {
      const response = await fetch(
        'http://127.0.0.1:5001/api/predict-leaf',
        {
          method: 'POST',
          body: formData
        }
      );

      const data: ApiResponse = await response.json();

      if (!response.ok) {
        throw new Error(data.error || 'Prediction failed.');
      }

      setResult(data);

      const newHistoryItem: HistoryItem = {
        id: Date.now(),
        fileName: image.name,
        predicted_disease: data.predicted_disease,
        confidence: data.confidence,
        date: new Date().toLocaleString()
      };

      const updatedHistory = [
        newHistoryItem,
        ...history
      ].slice(0, 10);

      setHistory(updatedHistory);

      localStorage.setItem(
        'leafPredictionHistory',
        JSON.stringify(updatedHistory)
      );

    } catch (err) {
      setError(
        err instanceof Error ? err.message : 'Something went wrong.'
      );
    } finally {
      setLoading(false);
    }
  };

  const handleReset = () => {
    setImage(null);
    setPreview('');
    setResult(null);
    setError('');
  };

  const handleClearHistory = () => {
    setHistory([]);
    localStorage.removeItem('leafPredictionHistory');
  };

  const disease = result
    ? diseaseInfo[result.predicted_disease]
    : null;

  return (
    <div className="min-h-screen px-4 py-10">
      <div className="mx-auto max-w-3xl">

        <button
          onClick={onBack}
          className="mb-6 text-sm font-medium text-green-700 hover:underline"
        >
          ← Back to Home
        </button>

        <div className="mb-8 text-center">
          <div className="mb-3 text-5xl">🌿</div>

          <h1 className="text-3xl font-bold text-gray-900">
            Rice Leaf Disease Detection
          </h1>

          <p className="mt-3 text-gray-600">
            Upload a rice leaf image and let our MobileNetV2 CNN model
            analyze possible diseases.
          </p>
        </div>

        {/* Image Upload */}

        <div className="rounded-2xl border border-gray-200 bg-white p-6 shadow-sm">

          <label
            htmlFor="leaf-image"
            className="flex min-h-64 cursor-pointer flex-col items-center justify-center rounded-xl border-2 border-dashed border-green-300 bg-green-50 p-6 text-center hover:bg-green-100"
          >
            {preview ? (
              <img
                src={preview}
                alt="Uploaded rice leaf"
                className="max-h-64 rounded-lg object-contain"
              />
            ) : (
              <>
                <span className="text-5xl">📷</span>

                <span className="mt-4 font-semibold text-gray-800">
                  Click to upload rice leaf image
                </span>

                <span className="mt-2 text-sm text-gray-500">
                  JPG, JPEG or PNG
                </span>
              </>
            )}
          </label>

          <input
            id="leaf-image"
            type="file"
            accept="image/*"
            className="hidden"
            onChange={(e) => handleImageChange(e.target.files?.[0])}
          />

          {error && (
            <p className="mt-4 text-sm text-red-600">{error}</p>
          )}

          <div className="mt-6 flex flex-wrap gap-3">

            <button
              onClick={handlePredict}
              disabled={!image || loading}
              className="flex-1 rounded-xl bg-green-700 px-5 py-3 font-semibold text-white hover:bg-green-800 disabled:cursor-not-allowed disabled:opacity-50"
            >
              {loading ? 'Analyzing Image...' : 'Detect Disease'}
            </button>

            <button
              onClick={handleReset}
              className="rounded-xl border border-gray-300 px-5 py-3 font-semibold text-gray-700 hover:bg-gray-100"
            >
              Reset
            </button>

          </div>
        </div>

        {/* Analysis Result */}

        {result && (
          <div className="mt-8 space-y-6">

            <div className="rounded-2xl border border-green-200 bg-white p-6 shadow-sm">

              <h2 className="text-xl font-bold text-gray-900">
                Analysis Result
              </h2>

              <div className="mt-5 rounded-xl bg-green-50 p-5">

                <p className="text-sm text-gray-600">
                  Predicted Disease
                </p>

                <h3 className="mt-1 text-2xl font-bold text-green-800">
                  {result.predicted_disease.replaceAll('_', ' ')}
                </h3>

                <p className="mt-2 text-lg font-semibold text-green-700">
                  {result.confidence.toFixed(2)}% confidence
                </p>

              </div>

              <h3 className="mb-4 mt-6 font-semibold text-gray-800">
                All Disease Predictions
              </h3>

              <div className="space-y-4">

                {result.all_predictions.map((item) => (
                  <div key={item.disease}>

                    <div className="mb-1 flex justify-between text-sm">

                      <span className="font-medium text-gray-700">
                        {item.disease.replaceAll('_', ' ')}
                      </span>

                      <span className="font-semibold text-gray-800">
                        {item.confidence.toFixed(2)}%
                      </span>

                    </div>

                    <div className="h-3 overflow-hidden rounded-full bg-gray-200">
                      <div
                        className="h-full rounded-full bg-green-600"
                        style={{
                          width: `${Math.min(item.confidence, 100)}%`
                        }}
                      />
                    </div>

                  </div>
                ))}

              </div>
            </div>

            {/* Disease Information */}

            {disease && (
              <div className="rounded-2xl border border-gray-200 bg-white p-6 shadow-sm">

                <h2 className="text-xl font-bold text-gray-900">
                  🌱 Disease Information
                </h2>

                <h3 className="mt-5 font-bold text-green-800">
                  Symptoms
                </h3>

                <ul className="mt-2 list-disc space-y-2 pl-5 text-gray-700">
                  {disease.symptoms.map((item) => (
                    <li key={item}>{item}</li>
                  ))}
                </ul>

                <h3 className="mt-5 font-bold text-green-800">
                  Possible Causes
                </h3>

                <p className="mt-2 text-gray-700">
                  {disease.causes}
                </p>

                <h3 className="mt-5 font-bold text-green-800">
                  Prevention Methods
                </h3>

                <ul className="mt-2 list-disc space-y-2 pl-5 text-gray-700">
                  {disease.prevention.map((item) => (
                    <li key={item}>{item}</li>
                  ))}
                </ul>

                <div className="mt-6 rounded-xl bg-yellow-50 p-4">

                  <h3 className="font-bold text-yellow-800">
                    Recommended Action
                  </h3>

                  <p className="mt-2 text-sm text-yellow-900">
                    {disease.action}
                  </p>

                </div>
              </div>
            )}

            <p className="text-xs text-gray-500">
              AI predictions are estimates, not confirmed diagnoses.
              Disease information is for educational purposes.
              Consult an agricultural expert before treatment decisions.
            </p>

          </div>
        )}

        {/* Prediction History */}

        <div className="mt-8 rounded-2xl border border-gray-200 bg-white p-6 shadow-sm">

          <div className="mb-5 flex items-center justify-between gap-3">

            <h2 className="text-xl font-bold text-gray-900">
              📋 Prediction History
            </h2>

            {history.length > 0 && (
              <button
                onClick={handleClearHistory}
                className="text-sm font-semibold text-red-600 hover:underline"
              >
                Clear History
              </button>
            )}

          </div>

          {history.length === 0 ? (
            <p className="text-sm text-gray-500">
              No prediction history yet. Upload a rice leaf image to get started.
            </p>
          ) : (
            <div className="space-y-3">

              {history.map((item) => (
                <div
                  key={item.id}
                  className="rounded-xl border border-gray-200 p-4"
                >

                  <div className="flex flex-wrap justify-between gap-2">

                    <div>

                      <p className="font-semibold text-gray-800">
                        {item.predicted_disease.replaceAll('_', ' ')}
                      </p>

                      <p className="mt-1 text-xs text-gray-500">
                        {item.fileName}
                      </p>

                      <p className="mt-1 text-xs text-gray-400">
                        {item.date}
                      </p>

                    </div>

                    <span className="font-bold text-green-700">
                      {item.confidence.toFixed(2)}%
                    </span>

                  </div>
                </div>
              ))}

            </div>
          )}

        </div>

      </div>
    </div>
  );
}
