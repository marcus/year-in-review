/**
 * Spotify track utilities
 *
 * Usage:
 *   import { getTrack, getTrackId, trackMap } from '../utils/spotify';
 *
 *   // Get track by ID
 *   const track = getTrack('1bHFGVgvmhnhDKAz1FnaoB');
 *
 *   // Extract ID from URL
 *   const id = getTrackId('https://open.spotify.com/track/1bHFGVgvmhnhDKAz1FnaoB?si=abc');
 *
 *   // Get track from URL directly
 *   const track = getTrackFromUrl(spotifyUrl);
 */

import spotifyTracks from '../data/spotify_tracks.json';

// Map of track ID → track object for O(1) lookups
export const trackMap = Object.fromEntries(
  spotifyTracks.map(track => [track.id, track])
);

// All tracks as array
export const allTracks = spotifyTracks;

/**
 * Get track metadata by Spotify track ID
 * @param {string} id - Spotify track ID (e.g., '1bHFGVgvmhnhDKAz1FnaoB')
 * @returns {object|null} Track object or null if not found
 */
export function getTrack(id) {
  return trackMap[id] || null;
}

/**
 * Extract track ID from a Spotify URL
 * @param {string} url - Spotify URL (e.g., 'https://open.spotify.com/track/1bHFGVgvmhnhDKAz1FnaoB?si=...')
 * @returns {string|null} Track ID or null if not a track URL
 */
export function getTrackId(url) {
  if (!url) return null;
  const match = url.match(/track\/([a-zA-Z0-9]+)/);
  return match ? match[1] : null;
}

/**
 * Get track metadata from a Spotify URL
 * @param {string} url - Spotify URL
 * @returns {object|null} Track object or null if not found
 */
export function getTrackFromUrl(url) {
  const id = getTrackId(url);
  return id ? getTrack(id) : null;
}

/**
 * Get multiple tracks by IDs
 * @param {string[]} ids - Array of track IDs
 * @returns {object[]} Array of track objects (excludes not found)
 */
export function getTracks(ids) {
  return ids.map(id => getTrack(id)).filter(Boolean);
}

/**
 * Get multiple tracks from URLs
 * @param {string[]} urls - Array of Spotify URLs
 * @returns {object[]} Array of track objects (excludes not found)
 */
export function getTracksFromUrls(urls) {
  return urls.map(url => getTrackFromUrl(url)).filter(Boolean);
}
