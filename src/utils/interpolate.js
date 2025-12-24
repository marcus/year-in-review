/**
 * Interpolate template variables in a string
 * Supports {object.property} syntax
 */
export function interpolateTemplate(template, context = {}) {
  if (!template || typeof template !== 'string') {
    return template;
  }

  return template.replace(/\{([^}]+)\}/g, (match, path) => {
    const keys = path.split('.');
    let value = context;

    for (const key of keys) {
      if (value && typeof value === 'object' && key in value) {
        value = value[key];
      } else {
        return match; // Return original if path not found
      }
    }

    return value ?? match;
  });
}
