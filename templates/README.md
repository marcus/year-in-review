# Creating Custom Sections

This guide explains how to create custom sections for your Year in Review.

## Quick Start

1. Copy the template files:
   ```bash
   cp templates/CustomSection.template.jsx src/components/MySection.jsx
   cp templates/CustomSection.template.css src/components/MySection.css
   ```

2. Update the component:
   - Rename the component function
   - Update the CSS class names
   - Customize the content

3. Register the section:

   In `src/App.jsx`:
   ```jsx
   import MySection from './components/MySection';

   // In the return statement:
   {isEnabled('my_section') && <MySection />}
   ```

   In `config.yaml`:
   ```yaml
   sections:
     enabled:
       - hero
       - by_the_numbers
       - my_section  # Add your section here
       # ...
   ```

## Available Hooks

### `useConfig()`
Access the full configuration object.

### `usePerson1()` / `usePerson2()`
Get person data including name and color.

### `useSectionConfig(sectionId)`
Get section-specific configuration from `sections.config`.

## Data Access

Stats are available from:
```jsx
import stats from '../data/stats.json';
```

Available data in `stats`:
- `stats.basic` - Total messages, first/last dates
- `stats.emojis` - Top emojis per person
- `stats.words` - Word frequency data
- `stats.patterns` - Messaging patterns (hourly, daily)
- `stats.spotify` - Shared Spotify links
- `stats.milestones` - Detected milestones

## Animation Patterns

Use Framer Motion for animations:

```jsx
import { motion } from 'framer-motion';
import { useInView } from 'react-intersection-observer';

// Scroll-triggered animation
const { ref, inView } = useInView({ triggerOnce: true });

<motion.div
  ref={ref}
  initial={{ opacity: 0, y: 30 }}
  animate={inView ? { opacity: 1, y: 0 } : {}}
  transition={{ duration: 0.6 }}
>
  Content here
</motion.div>
```

## CSS Variables

Use these variables for consistent styling:

```css
/* Colors */
--bg-primary, --bg-secondary, --bg-accent
--text-primary, --text-secondary
--person1-color, --person2-color

/* Spacing */
--spacing-xs, --spacing-sm, --spacing-md, --spacing-lg

/* Typography */
--font-family, --font-display, --font-mono

/* Effects */
--transition-smooth, --transition-spring
--border-radius
```

## Examples

Check the `examples/` directory for sample data files you can customize for your own project.
