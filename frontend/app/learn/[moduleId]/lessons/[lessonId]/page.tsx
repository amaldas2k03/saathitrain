import { Suspense } from "react";
import { Loading } from "@/components/Status";
import { LessonView } from "./LessonView";

export default function LessonPage() {
  return (
    <Suspense fallback={<Loading />}>
      <LessonView />
    </Suspense>
  );
}
