import React, { useState } from 'react';
import { useCities } from '../../hooks/useCities';

interface CitySelectorProps {
  selectedCities: string[];
  onChange: (cities: string[]) => void;
}

const CitySelector: React.FC<CitySelectorProps> = ({ selectedCities, onChange }) => {
  const { cities, loading, error, refetch } = useCities();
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
          <span key={city} className="inline-flex items-center px-3 py-1 rounded-full text-sm font-medium bg-emerald-100 text-emerald-900 dark:bg-emerald-900/50 dark:text-emerald-300">
            {city}
            <button
              type="button"
              className="ml-2 inline-flex items-center p-0.5 rounded-full text-emerald-400 hover:bg-emerald-200 hover:text-emerald-900 dark:hover:bg-emerald-800 dark:hover:text-emerald-200 transition-colors"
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
          className="w-full p-4 pl-10 text-sm text-slate-900 glass-input rounded-xl dark:text-white dark:focus:ring-emerald-500 dark:focus:border-emerald-500 disabled:opacity-50 transition-all"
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

      {error && (
        <p className="mt-2 text-sm text-red-600 dark:text-red-400" role="alert">
          Couldn&apos;t load the city list. {error}{' '}
          <button type="button" onClick={() => refetch()} className="font-semibold underline">Retry</button>
        </p>
      )}

      {isOpen && searchTerm && !loading && !error && (
        <div className="absolute z-10 w-full mt-1 glass-menu rounded-xl max-h-60 overflow-y-auto">
          {filteredCities.length > 0 ? (
            <ul className="py-2 text-sm text-slate-700 dark:text-slate-200">
              {filteredCities.map((city) => (
                <li key={city.id}>
                  <button
                    type="button"
                    className="inline-flex w-full px-4 py-2 hover:bg-white/50 dark:hover:bg-white/10 dark:hover:text-white text-left"
                    onClick={() => handleSelect(city.name)}
                  >
                    <div>
                      <span className="font-semibold text-slate-900 dark:text-white">{city.name}</span>
                      <span className="text-slate-500 dark:text-slate-400 ml-2">{city.state}</span>
                    </div>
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
