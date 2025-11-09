# Frontend Testing

## Current Approach

Manual testing checklist until automated tests are added.

### Character Selection
- [ ] Click Santa → form appears
- [ ] Click Wise Men → form appears
- [ ] Back button works

### Form Validation
- [ ] Required fields enforced
- [ ] Age validation (1-18)
- [ ] Name length (<50 chars)
- [ ] Tone selector works

### Video Generation
- [ ] Progress updates shown
- [ ] Error states display correctly
- [ ] Video plays when complete
- [ ] Download button works

### Responsive Design
- [ ] Mobile (375px): Layout works
- [ ] Tablet (768px): Layout works
- [ ] Desktop (1440px): Layout works

## Linting

```bash
npm run lint
npm run lint -- --fix  # Auto-fix issues
```

## Future: Automated Tests

To add automated testing later:

```bash
npm install --save-dev @testing-library/react @testing-library/jest-dom jest
```

Example component test:

```typescript
import { render, screen } from '@testing-library/react'
import CharacterSelector from '@/components/CharacterSelector'

test('renders both characters', () => {
  render(<CharacterSelector selectedCharacter={null} onSelect={() => {}} />)
  expect(screen.getByText('Santa Claus')).toBeInTheDocument()
  expect(screen.getByText('Los Reyes Magos')).toBeInTheDocument()
})
```

See [Next.js testing docs](https://nextjs.org/docs/testing) for setup details.
