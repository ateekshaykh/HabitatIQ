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
  /** IPC/BNS crimes registered per 100k people (NCRB, 2024): everyday and serious crime together. */
  crime_rate: number;
  /** Serious violent crime per 100k (NCRB's violent crimes without simple hurt); null outside the embedded dataset. */
  violent_crime_rate: number | null;
  /** What the crime figures cover: NCRB's own city rate, the city's police area, or the whole district. */
  crime_basis: 'published' | 'police_unit' | 'district';
  livability_score: number;
}

export interface ScoreBreakdown {
  aqi_score: number;
  crime_score: number;
  /** The two halves of crime_score; the violent half is null when a city has no violent-crime figure. */
  crime_registered_score: number;
  crime_violent_score: number | null;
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
