import { render, screen } from "@testing-library/react";
import { expect, test } from "vitest";

import Home from "./page";

// TODO: Revoir ce test quand la page d'accueil sera faite
test("La page d'accueil affiche le nom de l'application", () => {
    render(<Home />);

    expect(
        screen.getByRole("heading", { level: 1, name: "Dietetic Master" }),
    ).toBeInTheDocument();
});
