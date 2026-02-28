// hooks/useScrollAnimation.js
// Intersection Observer hook — adds .is-visible when element enters viewport
import { useEffect, useRef } from 'react'

export function useScrollAnimation(options = {}) {
    const ref = useRef(null)

    useEffect(() => {
        const el = ref.current
        if (!el) return

        const observer = new IntersectionObserver(
            ([entry]) => {
                if (entry.isIntersecting) {
                    entry.target.classList.add('is-visible')
                    // Once visible, no need to keep observing (unless we want repeat)
                    if (!options.repeat) observer.unobserve(entry.target)
                } else if (options.repeat) {
                    entry.target.classList.remove('is-visible')
                }
            },
            { threshold: options.threshold || 0.15, rootMargin: options.rootMargin || '0px' }
        )

        observer.observe(el)
        return () => observer.disconnect()
    }, [])

    return ref
}

// Animate multiple children with stagger
export function useStaggerAnimation(options = {}) {
    const ref = useRef(null)

    useEffect(() => {
        const container = ref.current
        if (!container) return

        const children = container.querySelectorAll('.stagger-child')

        const observer = new IntersectionObserver(
            ([entry]) => {
                if (entry.isIntersecting) {
                    children.forEach((child, i) => {
                        setTimeout(() => child.classList.add('is-visible'), i * 80)
                    })
                    if (!options.repeat) observer.unobserve(entry.target)
                }
            },
            { threshold: 0.1 }
        )

        observer.observe(container)
        return () => observer.disconnect()
    }, [])

    return ref
}
