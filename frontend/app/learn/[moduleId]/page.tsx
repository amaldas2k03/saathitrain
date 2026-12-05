import { Suspense } from "react";
import { Loading } from "@/components/Status";
import { ModuleView } from "./ModuleView";

export default function ModulePage() {
  return (
    <Suspense fallback={<Loading />}>
      <ModuleView />
    </Suspense>
  );
}
