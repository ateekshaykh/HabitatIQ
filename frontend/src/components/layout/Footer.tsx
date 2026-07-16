import { useState } from 'react';

const Footer = () => {
  const [showAbout, setShowAbout] = useState(false);

  return (
    <>
      <footer className="bg-white dark:bg-slate-900 border-t border-slate-200 dark:border-slate-800 mt-auto">
        <div className="mx-auto w-full max-w-screen-xl p-4 md:flex md:items-center md:justify-between">
          <span className="text-sm text-slate-500 sm:text-center dark:text-slate-400">© 2026 <a href="/" className="hover:underline">HabitatIQ™</a>. All Rights Reserved.
          </span>
          <ul className="flex flex-wrap items-center mt-3 text-sm font-medium text-slate-500 dark:text-slate-400 sm:mt-0">
              <li>
                  <button 
                    onClick={() => setShowAbout(true)}
                    className="hover:underline me-4 md:me-6 cursor-pointer bg-transparent border-none p-0 text-inherit"
                  >
                    About
                  </button>
              </li>
              <li>
                  <a href="#" className="hover:underline me-4 md:me-6">Privacy Policy</a>
              </li>
              <li>
                  <a href="#" className="hover:underline me-4 md:me-6">Licensing</a>
              </li>
              <li>
                  <a href="#" className="hover:underline">Contact</a>
              </li>
          </ul>
        </div>
      </footer>

      {/* About Modal */}
      {showAbout && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
          <div className="bg-white dark:bg-slate-800 rounded-lg max-w-2xl w-full max-h-[80vh] overflow-y-auto">
            <div className="p-6">
              <div className="flex justify-between items-center mb-4">
                <h2 className="text-2xl font-bold text-slate-900 dark:text-white">About HabitatIQ</h2>
                <button 
                  onClick={() => setShowAbout(false)}
                  className="text-slate-500 hover:text-slate-700 dark:text-slate-400 dark:hover:text-slate-200 text-2xl"
                >
                  &times;
                </button>
              </div>
              
              <div className="space-y-4 text-slate-600 dark:text-slate-300">
                <p>
                  <strong className="text-slate-900 dark:text-white">HabitatIQ</strong> is an AI-powered platform that helps you discover the best cities to live in India. We analyze multiple livability factors to provide personalized city recommendations based on your family's needs.
                </p>

                <div>
                  <h3 className="text-lg font-semibold text-slate-900 dark:text-white mb-2">What We Do</h3>
                  <p>
                    We aggregate and analyze real-time data from multiple sources to evaluate cities across key livability parameters:
                  </p>
                  <ul className="list-disc list-inside mt-2 space-y-1">
                    <li><strong>Air Quality Index (AQI)</strong> - Real-time air quality data from Open-Meteo</li>
                    <li><strong>Safety</strong> - Crime rates based on official NCRB data</li>
                    <li><strong>Education</strong> - Literacy rates from Census data</li>
                    <li><strong>Climate</strong> - Temperature and weather conditions</li>
                    <li><strong>Population Density</strong> - Urban crowding metrics</li>
                  </ul>
                </div>

                <div>
                  <h3 className="text-lg font-semibold text-slate-900 dark:text-white mb-2">How It Works</h3>
                  <ol className="list-decimal list-inside space-y-2">
                    <li>
                      <strong>Ask Away</strong> - Tell us about your preferences (e.g., "Suggest a city for my family" or "Which city has the cleanest air?")
                    </li>
                    <li>
                      <strong>AI Analysis</strong> - Our AI processes your request and analyzes real-time city data
                    </li>
                    <li>
                      <strong>Get Recommendations</strong> - Receive personalized city recommendations with detailed breakdowns
                    </li>
                    <li>
                      <strong>Compare & Decide</strong> - Compare multiple cities side-by-side to make an informed decision
                    </li>
                  </ol>
                </div>

                <div>
                  <h3 className="text-lg font-semibold text-slate-900 dark:text-white mb-2">Our Technology</h3>
                  <p>
                    HabitatIQ combines rule-based analysis with AI capabilities to provide accurate, data-driven recommendations. We pull live weather and air quality data from Open-Meteo and demographic data from official government sources to ensure our recommendations are based on the latest available information.
                  </p>
                </div>

                <p className="text-sm text-slate-500 dark:text-slate-400 pt-4 border-t border-slate-200 dark:border-slate-700">
                  © 2026 HabitatIQ™ - Helping you find your perfect home.
                </p>
              </div>
            </div>
          </div>
        </div>
      )}
    </>
  );
};

export default Footer;
