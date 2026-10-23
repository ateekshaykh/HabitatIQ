import type { ChatMessage, CityDetail } from '../types';

// Real responses captured from the app's own API (compare Chennai, Delhi and Mumbai; ask which city has the
// cleanest air), so the landing page preview shows exactly what the app produces. Refresh by re-running those
// two requests if the scoring rules change.

export const previewCities: CityDetail[] = [
  {
    "id": 7,
    "name": "Chennai",
    "state": "Tamil Nadu",
    "latitude": 13.0827,
    "longitude": 80.2707,
    "livability_score": 83,
    "metrics": {
      "aqi": 48,
      "avg_temperature": 26.9,
      "population": 6748026,
      "population_density": 15840,
      "literacy_rate": 90.3,
      "crime_rate": 310.0,
      "livability_score": 83
    },
    "score_breakdown": {
      "aqi_score": 27.7,
      "crime_score": 17.6,
      "literacy_score": 18.6,
      "temperature_score": 15.0,
      "density_score": 3.8,
      "weighted_scores": {
        "aqi": 27.7,
        "crime": 17.6,
        "literacy": 18.6,
        "temperature": 15.0,
        "density": 3.8
      },
      "strengths": [
        "Air Quality",
        "Education (Literacy)",
        "Climate (Temperature)"
      ],
      "weaknesses": [
        "Crowding (Density)"
      ]
    },
    "ai_explanation": "Chennai has a livability score of 83/100. Strengths include Air Quality, Education (Literacy), Climate (Temperature). Areas for improvement include Crowding (Density)."
  },
  {
    "id": 5,
    "name": "Delhi",
    "state": "Delhi",
    "latitude": 28.7041,
    "longitude": 77.1025,
    "livability_score": 54,
    "metrics": {
      "aqi": 152,
      "avg_temperature": 21.7,
      "population": 16787941,
      "population_density": 11313,
      "literacy_rate": 86.2,
      "crime_rate": 1050.0,
      "livability_score": 54
    },
    "score_breakdown": {
      "aqi_score": 13.7,
      "crime_score": 2.0,
      "literacy_score": 17.4,
      "temperature_score": 15.0,
      "density_score": 5.5,
      "weighted_scores": {
        "aqi": 13.7,
        "crime": 2.0,
        "literacy": 17.4,
        "temperature": 15.0,
        "density": 5.5
      },
      "strengths": [
        "Education (Literacy)",
        "Climate (Temperature)"
      ],
      "weaknesses": [
        "Safety (Crime Rate)"
      ]
    },
    "ai_explanation": "Delhi has a livability score of 54/100. Strengths include Education (Literacy), Climate (Temperature). Areas for improvement include Safety (Crime Rate)."
  },
  {
    "id": 1,
    "name": "Mumbai",
    "state": "Maharashtra",
    "latitude": 19.076,
    "longitude": 72.8777,
    "livability_score": 54,
    "metrics": {
      "aqi": 219,
      "avg_temperature": 30.3,
      "population": 12442373,
      "population_density": 20620,
      "literacy_rate": 89.7,
      "crime_rate": 345.0,
      "livability_score": 54
    },
    "score_breakdown": {
      "aqi_score": 4.1,
      "crime_score": 16.6,
      "literacy_score": 18.4,
      "temperature_score": 12.2,
      "density_score": 2.9,
      "weighted_scores": {
        "aqi": 4.1,
        "crime": 16.6,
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
    "ai_explanation": "Mumbai has a livability score of 54/100. Strengths include Education (Literacy), Climate (Temperature). Areas for improvement include Air Quality, Crowding (Density)."
  }
];

export const previewSummary =
  "Chennai comes out on top with a livability score of 83. It has notable strengths in Air Quality, Education (Literacy), Climate (Temperature). Meanwhile, Delhi trails with a score of 54.";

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
          "Safety (Crime Rate)",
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
          "Safety (Crime Rate)",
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
