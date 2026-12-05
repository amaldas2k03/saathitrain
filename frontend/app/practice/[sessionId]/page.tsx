import { Suspense } from "react";
import { Loading } from "@/components/Status";
import { SessionView } from "./SessionView";

export default function SessionPage() {
  return (
    <Suspense fallback={<Loading />}>
      <SessionView />
    </Suspense>
  );
}
