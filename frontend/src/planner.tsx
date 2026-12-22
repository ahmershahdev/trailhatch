import { useEffect, useState } from "react";
import { createRoot } from "react-dom/client";

type Estimate = {
  base: number;
  budget: number;
  days: number;
  valid: boolean;
};

const field = (name: string) => document.querySelector<HTMLInputElement | HTMLSelectElement>("[name='" + name + "']");

function getEstimate(rates: Record<string, number>): Estimate {
  const destination = field("destination")?.value ?? "";
  const start = Date.parse(field("start")?.value ?? "");
  const end = Date.parse(field("end")?.value ?? "");
  const days = (end - start) / 86_400_000 + 1;
  const travelers = Number(field("travelers")?.value);
  const budget = Number(field("budget")?.value);
  const rate = rates[destination];
  const valid = Number.isInteger(days) && days >= 1 && days <= 14 && Number.isInteger(travelers) && travelers > 0 && Number.isFinite(rate) && budget > 0;
  return {days, budget, base: days * travelers * rate, valid};
}

function Preview({rates}: {rates: Record<string, number>}) {
  const [estimate, setEstimate] = useState(() => getEstimate(rates));
  useEffect(() => {
    const form = document.querySelector(".planner-form");
    const update = () => setEstimate(getEstimate(rates));
    form?.addEventListener("input", update);
    form?.addEventListener("change", update);
    return () => {
      form?.removeEventListener("input", update);
      form?.removeEventListener("change", update);
    };
  }, [rates]);
  if (!estimate.valid) return <p>Enter valid dates, travelers and a budget to preview daily expenses.</p>;
  const remaining = estimate.budget - estimate.base;
  return <div aria-live="polite">
    <strong>Estimated daily expenses · {estimate.days} {estimate.days === 1 ? "day" : "days"}</strong>
    <p>US${estimate.base.toLocaleString()} for accommodation and daily costs. {remaining >= 0
      ? "US$" + remaining.toLocaleString() + " available for activities."
      : "Estimated daily costs exceed your budget by US$" + Math.abs(remaining).toLocaleString() + "."}</p>
  </div>;
}

const target = document.getElementById("budget-preview");
if (target) {
  const rates = JSON.parse(target.dataset.rates ?? "{}") as Record<string, number>;
  createRoot(target).render(<Preview rates={rates}/>);
}
