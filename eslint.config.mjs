import tsParser from "@typescript-eslint/parser";
import nextPlugin from "eslint-config-next";

export default [
  {
    ignores: ["node_modules/**", ".next/**", "dist/**", "build/**"],
  },
  {
    files: ["**/*.{js,mjs,cjs,ts,tsx}"],
    languageOptions: {
      ecmaVersion: "latest",
      sourceType: "module",
      parser: tsParser,
      parserOptions: {
        ecmaFeatures: {
          jsx: true,
        },
      },
    },
    plugins: {
      next: nextPlugin,
    },
    rules: {
      ...nextPlugin.rules,
    },
  },
];
