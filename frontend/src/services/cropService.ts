import { FarmInput, PredictionResponse, RecommendedCrop } from '../types';
import { CROP_DATABASE } from '../data/cropDetailsData';

/**
 * Experimental client-side fallback.
 * This is a heuristic ranking, NOT a Bangladesh-validated ANN prediction.
 * Regional surplus and live weather analysis are not implemented here.
 */
export function generateLocalPrediction(input: FarmInput): PredictionResponse {
  const seasonalCrops: Record<string, string[]> = {
    'Rabi': ['Potato', 'Tomato', 'Maize', 'Beans', 'Carrot', 'Cabbage'],
    'Kharif-I': ['Maize', 'Green Chilli', 'Tomato', 'Paddy', 'Beans', 'Cabbage'],
    'Kharif-II': ['Paddy', 'Maize', 'Green Chilli', 'Tomato', 'Beans', 'Cabbage']
  };

  const crops = seasonalCrops[input.season] || seasonalCrops['Rabi'];

  const recommended_crops: RecommendedCrop[] = crops.map((name, index) => {
    const meta = CROP_DATABASE[name];
    let score = 85 - index * 3;

    if (input.soilType === 'Clay' && ['Paddy'].includes(name)) score += 3;
    if (input.soilType === 'Sandy' && ['Carrot', 'Potato'].includes(name)) score += 2;
    if (input.soilType === 'Loam') score += 2;
    if (input.irrigation === 'Irrigated') score += 1;

    return {
      ...(meta || {}),
      name,
      score: Math.min(95, Math.max(60, Number(score.toFixed(1))))
    };
  });

  return {
    recommended_crops,
    district: input.district,
    season: input.season
  };
}
