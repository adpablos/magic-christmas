# Frontend Testing Guide

Testing setup for the MagicMessage Next.js frontend.

## Future Testing Implementation

The frontend is structured to support comprehensive testing. Here's the recommended setup:

### Testing Stack

```bash
npm install --save-dev @testing-library/react @testing-library/jest-dom @testing-library/user-event jest jest-environment-jsdom
```

### Test Structure

```
frontend/
├── __tests__/
│   ├── components/
│   │   ├── CharacterSelector.test.tsx
│   │   ├── VideoForm.test.tsx
│   │   └── VideoPlayer.test.tsx
│   ├── lib/
│   │   └── api.test.ts
│   └── pages/
│       └── index.test.tsx
├── jest.config.js
└── jest.setup.js
```

### Example Component Test

```typescript
import { render, screen, fireEvent } from '@testing-library/react'
import CharacterSelector from '@/components/CharacterSelector'

describe('CharacterSelector', () => {
  it('renders both character options', () => {
    const onSelect = jest.fn()
    render(<CharacterSelector selectedCharacter={null} onSelect={onSelect} />)

    expect(screen.getByText('Santa Claus')).toBeInTheDocument()
    expect(screen.getByText('Los Reyes Magos')).toBeInTheDocument()
  })

  it('calls onSelect when character is clicked', () => {
    const onSelect = jest.fn()
    render(<CharacterSelector selectedCharacter={null} onSelect={onSelect} />)

    fireEvent.click(screen.getByText('Santa Claus'))
    expect(onSelect).toHaveBeenCalledWith('santa')
  })
})
```

### Example API Test

```typescript
import { videoApi } from '@/lib/api'
import axios from 'axios'

jest.mock('axios')
const mockedAxios = axios as jest.Mocked<typeof axios>

describe('videoApi', () => {
  it('generates video successfully', async () => {
    const mockResponse = {
      data: {
        job_id: 'test-123',
        status: 'pending',
        message: 'Started'
      }
    }

    mockedAxios.create.mockReturnThis()
    mockedAxios.post.mockResolvedValue(mockResponse)

    const result = await videoApi.generateVideo({
      character: 'santa',
      name: 'Test',
      age: 5,
      achievement: 'being great',
      wish: 'a toy',
      tone: 'warm'
    })

    expect(result.job_id).toBe('test-123')
  })
})
```

### Jest Configuration

```javascript
// jest.config.js
const nextJest = require('next/jest')

const createJestConfig = nextJest({
  dir: './',
})

const customJestConfig = {
  setupFilesAfterEnv: ['<rootDir>/jest.setup.js'],
  testEnvironment: 'jest-environment-jsdom',
  moduleNameMapper: {
    '^@/(.*)$': '<rootDir>/$1',
  },
  collectCoverageFrom: [
    'components/**/*.{js,jsx,ts,tsx}',
    'app/**/*.{js,jsx,ts,tsx}',
    'lib/**/*.{js,jsx,ts,tsx}',
    '!**/*.d.ts',
    '!**/node_modules/**',
  ],
}

module.exports = createJestConfig(customJestConfig)
```

### Running Tests

```bash
# Run all tests
npm test

# Run tests in watch mode
npm test -- --watch

# Run tests with coverage
npm test -- --coverage

# Run specific test file
npm test CharacterSelector.test
```

### E2E Testing with Playwright

For end-to-end testing:

```bash
npm install --save-dev @playwright/test
```

```typescript
// e2e/video-generation.spec.ts
import { test, expect } from '@playwright/test'

test('complete video generation flow', async ({ page }) => {
  await page.goto('http://localhost:3000')

  // Select Santa character
  await page.click('text=Santa Claus')

  // Fill form
  await page.fill('input[name="name"]', 'Test Child')
  await page.fill('input[name="age"]', '7')
  await page.fill('input[name="achievement"]', 'being awesome')
  await page.fill('input[name="wish"]', 'a test gift')

  // Submit
  await page.click('button:has-text("Crear Video Mágico")')

  // Wait for progress
  await expect(page.locator('text=Creando tu video mágico')).toBeVisible()
})
```

### Linting

```bash
# Run ESLint
npm run lint

# Fix auto-fixable issues
npm run lint -- --fix
```

### Type Checking

```bash
# Run TypeScript type checker
npx tsc --noEmit
```

### Pre-commit Hooks

```json
{
  "husky": {
    "hooks": {
      "pre-commit": "npm run lint && npm test"
    }
  }
}
```

## Current Manual Testing

Until automated tests are set up, test manually:

1. **Character Selection**
   - Click Santa → form appears
   - Click Wise Men → form appears
   - Back button returns to selection

2. **Form Validation**
   - Empty fields → error
   - Invalid age → error
   - Valid data → submission works

3. **Video Generation**
   - Progress updates correctly
   - Error handling works
   - Video player shows when done

4. **Responsive Design**
   - Test on mobile (375px)
   - Test on tablet (768px)
   - Test on desktop (1440px)

## Browser Testing

Test on:
- Chrome (latest)
- Firefox (latest)
- Safari (latest)
- Edge (latest)

## Accessibility Testing

```bash
npm install --save-dev @axe-core/react
```

Check for:
- Keyboard navigation
- Screen reader compatibility
- Color contrast
- ARIA labels

## Performance Testing

Use Lighthouse in Chrome DevTools:
- Performance score > 90
- Accessibility score > 95
- Best Practices score > 90
- SEO score > 90
