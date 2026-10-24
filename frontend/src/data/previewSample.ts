import type { ChatMessage, CityDetail } from '../types';

// Responses captured from the app's own API (compare Chennai, Delhi and Mumbai; ask which city has the cleanest air).
// The three cities' demographic figures and scores are recomputed from the current data and scoring rules on top of the
// captured air quality and temperature, so the landing page preview matches what the app produces. Re-capture the two
// requests, or rerun that computation, when the data or the scoring rules change.

export const previewCities: CityDetail[] = [
  {
    "id": 7,
    "name": "Chennai",
    "state": "Tamil Nadu",
    "latitude": 13.0827,
    "longitude": 80.2707,
    "livability_score": 86,
    "metrics": {
      "aqi": 48,
      "avg_temperature": 26.9,
      "population": 4646732,
      "population_density": 26553,
      "literacy_rate": 90.2,
      "crime_rate": 181.3,
      "violent_crime_rate": 9.1,
      "crime_basis": "published",
      "livability_score": 86
    },
    "score_breakdown": {
      "aqi_score": 27.7,
      "crime_score": 22.8,
      "crime_registered_score": 22.2,
      "crime_violent_score": 23.4,
      "literacy_score": 18.6,
      "temperature_score": 15.0,
      "density_score": 2.0,
      "weighted_scores": {
        "aqi": 27.7,
        "crime": 22.8,
        "literacy": 18.6,
        "temperature": 15.0,
        "density": 2.0
      },
      "strengths": [
        "Air Quality",
        "Safety (Crime)",
        "Education (Literacy)",
        "Climate (Temperature)"
      ],
      "weaknesses": [
        "Crowding (Density)"
      ]
    },
    "ai_explanation": "Chennai has a livability score of 86/100. Strengths include Air Quality, Safety (Crime), Education (Literacy), Climate (Temperature). Areas for improvement include Crowding (Density)."
  },
  {
    "id": 5,
    "name": "Delhi",
    "state": "Delhi",
    "latitude": 28.7041,
    "longitude": 77.1025,
    "livability_score": 55,
    "metrics": {
      "aqi": 152,
      "avg_temperature": 21.7,
      "population": 16787941,
      "population_density": 11320,
      "literacy_rate": 86.2,
      "crime_rate": 1688.0,
      "violent_crime_rate": 64.6,
      "crime_basis": "published",
      "livability_score": 55
    },
    "score_breakdown": {
      "aqi_score": 13.7,
      "crime_score": 3.1,
      "crime_registered_score": 2.0,
      "crime_violent_score": 4.2,
      "literacy_score": 17.4,
      "temperature_score": 15.0,
      "density_score": 5.5,
      "weighted_scores": {
        "aqi": 13.7,
        "crime": 3.1,
        "literacy": 17.4,
        "temperature": 15.0,
        "density": 5.5
      },
      "strengths": [
        "Education (Literacy)",
        "Climate (Temperature)"
      ],
      "weaknesses": [
        "Safety (Crime)"
      ]
    },
    "ai_explanation": "Delhi has a livability score of 55/100. Strengths include Education (Literacy), Climate (Temperature). Areas for improvement include Safety (Crime)."
  },
  {
    "id": 1,
    "name": "Mumbai",
    "state": "Maharashtra",
    "latitude": 19.076,
    "longitude": 72.8777,
    "livability_score": 57,
    "metrics": {
      "aqi": 219,
      "avg_temperature": 30.3,
      "population": 12442373,
      "population_density": 20634,
      "literacy_rate": 89.7,
      "crime_rate": 279.3,
      "violent_crime_rate": 19.7,
      "crime_basis": "published",
      "livability_score": 57
    },
    "score_breakdown": {
      "aqi_score": 4.1,
      "crime_score": 19.0,
      "crime_registered_score": 19.3,
      "crime_violent_score": 18.6,
      "literacy_score": 18.4,
      "temperature_score": 12.2,
      "density_score": 2.9,
      "weighted_scores": {
        "aqi": 4.1,
        "crime": 19.0,
        "literacy": 18.4,
        "temperature": 12.2,
        "density": 2.9
      },
      "strengths": [
        "Education (Literacy)",
        "Climate (Temperature)"
      ],
      "weaknesses": [
        "Air Quality",
        "Crowding (Density)"
      ]
    },
    "ai_explanation": "Mumbai has a livability score of 57/100. Strengths include Education (Literacy), Climate (Temperature). Areas for improvement include Air Quality, Crowding (Density)."
  }
];

export const previewSummary =
  "Chennai comes out on top with a livability score of 86. It has notable strengths in Air Quality, Safety (Crime), Education (Literacy), Climate (Temperature). Meanwhile, Mumbai trails with a score of 57.";

const fixedDate = new Date('2026-10-20T10:00:00Z');

export const previewChat: ChatMessage[] = [
  {
    "id": "u1",
    "role": "user",
    "content": "Which city has the cleanest air?",
    "timestamp": fixedDate
  },
  {
    "id": "a1",
    "role": "assistant",
    "content": "Based on your request, here are the top recommended cities. I focused on 'aqi' as a key factor.",
    "recommendations": [
      {
        "city": "Coimbatore",
        "score": 43,
        "metric": "aqi",
        "reason": "Excellent aqi: 43",
        "strengths": [
          "Air Quality",
          "Safety (Crime)",
          "Education (Literacy)",
          "Climate (Temperature)"
        ],
        "weaknesses": []
      },
      {
        "city": "Thiruvananthapuram",
        "score": 46,
        "metric": "aqi",
        "reason": "Excellent aqi: 46",
        "strengths": [
          "Air Quality",
          "Education (Literacy)",
          "Climate (Temperature)",
          "Crowding (Density)"
        ],
        "weaknesses": []
      },
      {
        "city": "Chennai",
        "score": 48,
        "metric": "aqi",
        "reason": "Excellent aqi: 48",
        "strengths": [
          "Air Quality",
          "Safety (Crime)",
          "Education (Literacy)",
          "Climate (Temperature)"
        ],
        "weaknesses": [
          "Crowding (Density)"
        ]
      }
    ],
    "follow_up_questions": [
      "Tell me more about Coimbatore",
      "What about other parameters like crime rate?",
      "Can you compare these cities?"
    ],
    "timestamp": fixedDate
  }
];
