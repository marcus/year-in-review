/**
 * Configuration loader for Year in Review
 *
 * Loads config from generated config.json (built from config.yaml by build_config.py)
 */

import configData from '../data/config.json';

// Export the full config
export const config = configData;

// Convenience accessors
export const person1 = config.people.person1;
export const person2 = config.people.person2;
export const dates = config.dates;
export const hero = config.hero;
export const theme = config.theme;
export const sections = config.sections;

/**
 * Check if a section is enabled
 * @param {string} sectionId - The section identifier
 * @returns {boolean}
 */
export const isSectionEnabled = (sectionId) =>
  config.sections.enabled.includes(sectionId);

/**
 * Get section-specific config
 * @param {string} sectionId - The section identifier
 * @returns {object}
 */
export const getSectionConfig = (sectionId) =>
  config.sections.config?.[sectionId] || {};

export default config;
