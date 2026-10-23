export interface City {
  id: number;
  name: string;
  state: string;
  latitude: number;
  longitude: number;
  livability_score: number;
}

export interface LivabilityMetrics {
  aqi: number;
  avg_temperature: number;
  /** 2011 Census count within the municipal limits; null while the city's area is not verified. */
  population: number | null;
  population_density: number;
  literacy_rate: number;
  crime_rate: number;
  livability_score: number;
}

export interface ScoreBreakdown {
  aqi_score: number;
  crime_score: number;
  literacy_score: number;
  temperature_score: number;
  density_score: number;
  weighted_scores: {
    aqi: number;
    crime: number;
    literacy: number;
    temperature: number;
    density: number;
  };
  strengths: string[];
  weaknesses: string[];
}

export interface CityDetail extends City {
  metrics: LivabilityMetrics;
  score_breakdown: ScoreBreakdown;
  ai_explanation: string;
}

export interface ComparisonResult {
  cities: CityDetail[];
  ai_summary: string;
}

export interface ChatMessage {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  data?: Record<string, unknown>;
  recommendations?: CityRecommendation[];
  follow_up_questions?: string[];
  timestamp: Date;
}

/** One earlier turn sent with a chat message, so follow-up questions can refer to the cities already discussed. */
export interface ChatHistoryItem {
  role: 'user' | 'assistant';
  content: string;
  /** For answers: the cities the answer was about (a comparison, a city card or recommendations). */
  cities?: string[];
}

export interface CityRecommendation {
  city: string;
  score: number;
  metric?: string;
  reason: string;
  strengths: string[];
  weaknesses: string[];
}

export interface ChatResponse {
  message: string;
  intent: string;
  data?: Record<string, unknown>;
  recommendations?: CityRecommendation[];
  follow_up_questions?: string[];
}
