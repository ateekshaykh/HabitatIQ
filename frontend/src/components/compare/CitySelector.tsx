import React, { useState } from 'react';
import { useCities } from '../../hooks/useCities';

interface CitySelectorProps {
  selectedCities: string[];
  onChange: (cities: string[]) => void;
}

const CitySelector: React.FC<CitySelectorProps> = ({ selectedCities, onChange }) => {
  const { cities, loading } = useCities();
  const [searchTerm, setSearchTerm] = useState('');
  const [isOpen, setIsOpen] = useState(false);

  const filteredCities = cities.filter(city => 
    city.name.toLowerCase().includes(searchTerm.toLowerCase()) &&
    !selectedCities.includes(city.name)
  );

  const handleSelect = (cityName: string) => {
    if (selectedCities.length < 3) {
      onChange([...selectedCities, cityName]);
      setSearchTerm('');
      setIsOpen(false);
    }
  };

  const handleRemove = (cityName: string) => {
    onChange(selectedCities.filter(c => c !== cityName));
  };

  return (
    <div className="w-full relative">
      <div className="flex flex-wrap gap-2 mb-3">
        {selectedCities.map(city => (
          <span key={city} className="inline-flex items-center px-3 py-1 rounded-full text-sm font-medium bg-indigo-100 text-indigo-800 dark:bg-indigo-900/50 dark:text-indigo-300">
            {city}
            <button
              type="button"
              className="ml-2 inline-flex items-center p-0.5 rounded-full text-indigo-400 hover:bg-indigo-200 hover:text-indigo-900 dark:hover:bg-indigo-800 dark:hover:text-indigo-200 transition-colors"
              onClick={() => handleRemove(city)}
            >
              <svg className="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M6 18L18 6M6 6l12 12"></path></svg>
            </button>
          </span>
        ))}
      </div>

      <div className="relative">
        <input
          type="text"
          className="w-full p-4 pl-10 text-sm text-slate-900 bg-white border border-slate-300 rounded-xl focus:ring-indigo-500 focus:border-indigo-500 dark:bg-slate-800 dark:border-slate-600 dark:placeholder-slate-400 dark:text-white dark:focus:ring-indigo-500 dark:focus:border-indigo-500 disabled:opacity-50 transition-all"
          placeholder={selectedCities.length >= 3 ? "Maximum 3 cities selected" : "Search to add a city..."}
          value={searchTerm}
          onChange={(e) => {
            setSearchTerm(e.target.value);
            setIsOpen(true);
          }}
          onFocus={() => setIsOpen(true)}
          disabled={selectedCities.length >= 3}
        />
        <div className="absolute inset-y-0 left-0 flex items-center pl-3 pointer-events-none">
          <svg className="w-4 h-4 text-slate-500 dark:text-slate-400" aria-hidden="true" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 20 20">
            <path stroke="currentColor" strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="m19 19-4-4m0-7A7 7 0 1 1 1 8a7 7 0 0 1 14 0Z"/>
          </svg>
        </div>
      </div>

      {isOpen && searchTerm && !loading && (
        <div className="absolute z-10 w-full mt-1 bg-white rounded-xl shadow-lg dark:bg-slate-800 border border-slate-200 dark:border-slate-700 max-h-60 overflow-y-auto">
          {filteredCities.length > 0 ? (
            <ul className="py-2 text-sm text-slate-700 dark:text-slate-200">
              {filteredCities.map((city) => (
                <li key={city.id}>
                  <button
                    type="button"
                    className="inline-flex w-full px-4 py-2 hover:bg-slate-100 dark:hover:bg-slate-700 dark:hover:text-white text-left items-center justify-between"
                    onClick={() => handleSelect(city.name)}
                  >
                    <div>
                      <span className="font-semibold text-slate-900 dark:text-white">{city.name}</span>
                      <span className="text-slate-500 dark:text-slate-400 ml-2">{city.state}</span>
                    </div>
                    <span className="text-xs font-medium text-indigo-600 dark:text-indigo-400 bg-indigo-50 dark:bg-indigo-900/30 px-2 py-1 rounded-full">
                      Score: {city.livability_score}
                    </span>
                  </button>
                </li>
              ))}
            </ul>
          ) : (
            <div className="p-4 text-sm text-slate-500 dark:text-slate-400 text-center">
              No cities found matching "{searchTerm}"
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default CitySelector;
