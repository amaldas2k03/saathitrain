import { Suspense } from "react";
import { Loading } from "@/components/Status";
import { QuizView } from "./QuizView";

export default function QuizPage() {
  return (
    <Suspense fallback={<Loading />}>
      <QuizView />
    </Suspense>
  );
}
