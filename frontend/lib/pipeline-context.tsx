"use client";

import { createContext, useCallback, useContext, useEffect, useState } from "react";
import { getProject } from "@/lib/api";

type StageStatus = "pending" | "running" | "complete" | "error";

interface StageState {
  brand_dna: StageStatus;
  market_research: StageStatus;
  campaign_kit: StageStatus;
  campaign_launch: StageStatus;
  campaign_monitor: StageStatus;
}

interface PipelineContextValue {
  stages: StageState;
  updateStage: (stage: keyof StageState, status: StageStatus) => void;
}

const DEFAULT_STAGES: StageState = {
  brand_dna: "pending",
  market_research: "pending",
  campaign_kit: "pending",
  campaign_launch: "pending",
  campaign_monitor: "pending",
};

const PipelineContext = createContext<PipelineContextValue>({
  stages: DEFAULT_STAGES,
  updateStage: () => {},
});

export function usePipelineState() {
  return useContext(PipelineContext);
}

export function PipelineProvider({
  projectId,
  children,
}: {
  projectId: string;
  children: React.ReactNode;
}) {
  const [stages, setStages] = useState<StageState>(DEFAULT_STAGES);

  const updateStage = useCallback(
    (stage: keyof StageState, status: StageStatus) => {
      setStages((prev) => ({ ...prev, [stage]: status }));
    },
    [],
  );

  // Hydrate initial state from project summary
  useEffect(() => {
    async function hydrate() {
      try {
        const project = await getProject(projectId);
        if (project.status === "completed") {
          setStages({
            brand_dna: "complete",
            market_research: "complete",
            campaign_kit: "complete",
            campaign_launch: "complete",
            campaign_monitor: "complete",
          });
        }
      } catch {
        // Ignore — pipeline may still be starting
      }
    }
    hydrate();
  }, [projectId]);

  return (
    <PipelineContext.Provider value={{ stages, updateStage }}>
      {children}
    </PipelineContext.Provider>
  );
}
