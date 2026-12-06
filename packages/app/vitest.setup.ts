import "@testing-library/jest-dom/vitest";
import { cleanup } from "@testing-library/react";
import { afterEach } from "vitest";

// Retire du DOM le composant affiché après chaque test,
// pour que les tests ne se gênent pas entre eux

afterEach(() => {
    cleanup();
});
