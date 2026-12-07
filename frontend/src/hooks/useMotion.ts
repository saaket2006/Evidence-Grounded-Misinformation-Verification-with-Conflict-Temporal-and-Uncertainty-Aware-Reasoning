import { useRef } from 'react';
import gsap from 'gsap';
import { useGSAP } from '@gsap/react';

gsap.registerPlugin(useGSAP);

/**
 * Subtle, reduced-motion-aware entrance animation for page containers and panels.
 * Uses transform + autoAlpha only (no layout properties) and cleans up via useGSAP.
 */
export function useSectionReveal(triggerDeps: unknown[] = []) {
  const scopeRef = useRef<HTMLDivElement>(null);

  useGSAP(
    () => {
      const mm = gsap.matchMedia();
      mm.add(
        {
          reduceMotion: '(prefers-reduced-motion: reduce)',
        },
        (context) => {
          const { reduceMotion } = context.conditions ?? {};
          const targets = gsap.utils.toArray<HTMLElement>('[data-reveal]');
          if (!targets.length) return;

          if (reduceMotion) {
            gsap.set(targets, { autoAlpha: 1, y: 0, clearProps: 'transform' });
            return;
          }

          gsap.from(targets, {
            autoAlpha: 0,
            y: 10,
            duration: 0.28,
            stagger: 0.045,
            ease: 'power2.out',
            clearProps: 'transform',
          });
        },
      );
      return () => mm.revert();
    },
    { scope: scopeRef, dependencies: triggerDeps, revertOnUpdate: true },
  );

  return scopeRef;
}
