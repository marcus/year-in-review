/**
 * React Context for configuration values
 *
 * Provides config to all components without prop drilling.
 * Use the custom hooks for convenient access.
 */

import { createContext, useContext } from 'react';
import config from '../config/config';

// Create context with config as default
const ConfigContext = createContext(config);

/**
 * Provider component - wrap your app with this
 */
export const ConfigProvider = ({ children }) => (
  <ConfigContext.Provider value={config}>
    {children}
  </ConfigContext.Provider>
);

/**
 * Hook to access full config
 */
export const useConfig = () => useContext(ConfigContext);

/**
 * Hook to access person1 data
 * @returns {{ name: string, short_name: string, color: string }}
 */
export const usePerson1 = () => useConfig().people.person1;

/**
 * Hook to access person2 data
 * @returns {{ name: string, short_name: string, color: string }}
 */
export const usePerson2 = () => useConfig().people.person2;

/**
 * Get person by name
 * @param {string} name - The person's name
 * @returns {object} The person object
 */
export const usePersonByName = (name) => {
  const { people } = useConfig();
  if (name === people.person1.name) return people.person1;
  if (name === people.person2.name) return people.person2;
  return null;
};

/**
 * Hook to check if a section is enabled
 * @param {string} sectionId
 * @returns {boolean}
 */
export const useSectionEnabled = (sectionId) => {
  const { sections } = useConfig();
  return sections.enabled.includes(sectionId);
};

/**
 * Hook to get section config
 * @param {string} sectionId
 * @returns {object}
 */
export const useSectionConfig = (sectionId) => {
  const { sections } = useConfig();
  return sections.config?.[sectionId] || {};
};

export default ConfigContext;
