import type { CodegenConfig } from "@graphql-codegen/cli";

const config: CodegenConfig = {
  schema: "../../services/gateway/schema.graphql",
  documents: ["src/operations/**/*.graphql", "../../apps/*/src/graphql/**/*.graphql"],
  generates: {
    "src/generated/graphql.ts": {
      plugins: ["typescript", "typescript-operations", "typescript-react-apollo"],
      config: {
        withHooks: true,
        scalars: { DateTime: "string" },
      },
    },
  },
};

export default config;