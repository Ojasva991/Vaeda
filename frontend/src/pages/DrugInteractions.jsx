import { useState } from "react";
import { Pill, X, Plus, AlertTriangle, Info, ShieldAlert, Search, ExternalLink } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { Spinner } from "@/components/ui/spinner";
import { useApi } from "@/hooks/useApi";
import { checkDrugInteractions, getMoreInfo, googleSearchUrl } from "@/api/drugInteractions";

const MAX_AUTO_WEB_LOOKUPS = 3;

function GoogleLink({ url, label = "Search on Google" }) {
  return (
    <a
      href={url}
      target="_blank"
      rel="noopener noreferrer"
      className="inline-flex items-center gap-1.5 text-sm font-medium text-primary underline underline-offset-2"
    >
      <Search className="size-4" /> {label} <ExternalLink className="size-3.5" />
    </a>
  );
}

function WebBlock({ name, web }) {
  if (!web) return null;
  if (web.state === "loading") {
    return (
      <div className="flex items-center gap-2 text-sm text-ink-soft">
        <Spinner size={16} /> Searching the web...
      </div>
    );
  }
  const data = web.data;
  if (web.state === "done" && data?.available) {
    return (
      <div className="space-y-2 rounded-[var(--radius-control)] bg-[var(--color-mist)] p-3">
        <p className="text-sm font-medium text-ink">
          {data.provider === "wikipedia" ? "From Wikipedia" : "From a web search (AI summary)"}
        </p>
        <p className="whitespace-pre-line text-sm text-ink-soft">{data.summary}</p>
        {data.sources?.length > 0 && (
          <div className="space-y-1">
            <p className="text-sm font-medium text-ink">Sources</p>
            <ul className="space-y-1">
              {data.sources.map((s) => (
                <li key={s.url}>
                  <a
                    href={s.url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="text-sm text-primary underline underline-offset-2"
                  >
                    {s.title}
                  </a>
                </li>
              ))}
            </ul>
          </div>
        )}
        <p className="text-sm text-ink-faint">{data.disclaimer}</p>
        <GoogleLink url={data.search_url} />
      </div>
    );
  }
  return (
    <div className="space-y-2 rounded-[var(--radius-control)] bg-[var(--color-mist)] p-3">
      <p className="text-sm text-ink-soft">
        Couldn&apos;t get a web summary for {name} right now. You can search it on Google yourself:
      </p>
      <GoogleLink url={data?.search_url ?? googleSearchUrl(name)} />
    </div>
  );
}

function MedicineCard({ item, web, onMore }) {
  const med = item.medicine;
  const loading = web?.state === "loading";
  return (
    <div className="space-y-3 rounded-[var(--radius-control)] border border-border p-4">
      <div className="flex flex-wrap items-center gap-2">
        <Pill className="size-4 text-primary" />
        <p className="text-base font-medium text-ink">{med ? med.generic_name : item.input_name}</p>
        {item.status === "known" && <Badge variant="neutral">India medicine list</Badge>}
        {item.status === "unknown" && <Badge variant="warning">Not in our list</Badge>}
      </div>

      {med && (
        <div className="space-y-2 text-sm text-ink-soft">
          {med.generic_name.toLowerCase() !== item.input_name.trim().toLowerCase() && (
            <p>
              You entered <span className="font-medium text-ink">{item.input_name}</span>
            </p>
          )}
          {med.brands.length > 0 && (
            <p>
              <span className="font-medium text-ink">Also sold as:</span> {med.brands.join(", ")}
            </p>
          )}
          <p>
            <span className="font-medium text-ink">Type:</span> {med.drug_class}
          </p>
          <p>
            <span className="font-medium text-ink">Used for:</span> {med.used_for}
          </p>
          <p>
            <span className="font-medium text-ink">Be careful:</span> {med.cautions}
          </p>
          {med.review_status === "unreviewed" && (
            <p className="text-ink-faint">
              This short overview was drafted with AI and has not yet been checked by a doctor or
              pharmacist.
            </p>
          )}
        </div>
      )}

      {item.status === "interaction_only" && (
        <p className="text-sm text-ink-soft">
          Recognised for interaction checks, but we have no overview text for it.
        </p>
      )}

      {item.status !== "unknown" && !web && (
        <Button type="button" variant="outline" className="w-full" onClick={() => onMore(item.input_name)} disabled={loading}>
          <Search className="size-4" /> More info from the web
        </Button>
      )}

      {item.status === "unknown" && !web && (
        <div className="space-y-2">
          <p className="text-sm text-ink-soft">We don&apos;t have this medicine in our list.</p>
          <Button type="button" variant="outline" className="w-full" onClick={() => onMore(item.input_name)}>
            <Search className="size-4" /> Search the web for it
          </Button>
          <GoogleLink url={googleSearchUrl(item.input_name)} />
        </div>
      )}

      <WebBlock name={item.input_name} web={web} />
    </div>
  );
}

export default function DrugInteractions() {
  const [drugs, setDrugs] = useState([]);
  const [inputValue, setInputValue] = useState("");
  const { run, isLoading, error } = useApi(checkDrugInteractions);
  const [result, setResult] = useState(null);
  const [webInfo, setWebInfo] = useState({});

  function addDrug() {
    const trimmed = inputValue.trim();
    if (!trimmed) return;
    if (drugs.some((d) => d.toLowerCase() === trimmed.toLowerCase())) {
      setInputValue("");
      return;
    }
    setDrugs((prev) => [...prev, trimmed]);
    setInputValue("");
  }

  function removeDrug(name) {
    setDrugs((prev) => prev.filter((d) => d !== name));
    setResult(null);
    setWebInfo({});
  }

  function handleKeyDown(e) {
    if (e.key === "Enter" || e.key === ",") {
      e.preventDefault();
      addDrug();
    }
  }

  async function loadWeb(name) {
    setWebInfo((prev) => ({ ...prev, [name]: { state: "loading" } }));
    try {
      const data = await getMoreInfo(name);
      setWebInfo((prev) => ({ ...prev, [name]: { state: "done", data } }));
    } catch {
      setWebInfo((prev) => ({ ...prev, [name]: { state: "error" } }));
    }
  }

  async function handleCheck() {
    // Typing a name and pressing the button without tapping "Add" should still work.
    const pending = inputValue.trim();
    const list =
      pending && !drugs.some((d) => d.toLowerCase() === pending.toLowerCase())
        ? [...drugs, pending]
        : drugs;
    if (list.length < 1) return;
    if (list !== drugs) {
      setDrugs(list);
      setInputValue("");
    }
    try {
      const data = await run(list);
      setResult(data);
      setWebInfo({});
      // Medicines we do not know: search the web automatically (a few at most).
      data.items
        .filter((i) => i.status === "unknown")
        .slice(0, MAX_AUTO_WEB_LOOKUPS)
        .forEach((i) => loadWeb(i.input_name));
    } catch {
      // error surfaced below via `error`
    }
  }

  const canCheck = (drugs.length > 0 || inputValue.trim().length > 0) && !isLoading;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-display text-2xl font-medium text-ink">Medicine Checker</h1>
        <p className="mt-1 text-sm text-ink-soft">
          Look up one medicine, or add several to check them against each other.
        </p>
      </div>

      <div className="flex items-start gap-2 rounded-[var(--radius-card)] border border-border bg-primary-light p-3 text-sm text-ink-soft">
        <Info className="mt-0.5 size-4 shrink-0 text-primary" />
        <p>
          This is <strong>not</strong> a complete drug database. Interactions come from a small,
          hand-picked list, so a combination that is not flagged is{" "}
          <strong>not confirmed safe</strong>. Always ask a pharmacist or doctor.
        </p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle className="text-base">Your medicines</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="flex gap-2">
            <Input
              placeholder="e.g. Dolo 650, Ecosprin, Warfarin"
              value={inputValue}
              onChange={(e) => setInputValue(e.target.value)}
              onKeyDown={handleKeyDown}
            />
            <Button type="button" variant="outline" onClick={addDrug}>
              <Plus className="size-4" /> Add
            </Button>
          </div>

          {drugs.length > 0 && (
            <div className="flex flex-wrap gap-2">
              {drugs.map((d) => (
                <Badge key={d} variant="neutral" className="gap-1.5 pr-1.5">
                  <Pill className="size-3" /> {d}
                  <button
                    type="button"
                    onClick={() => removeDrug(d)}
                    className="ml-1 rounded-full p-1 hover:bg-ink/10"
                    aria-label={`Remove ${d}`}
                  >
                    <X className="size-3.5" />
                  </button>
                </Badge>
              ))}
            </div>
          )}

          {error && <p className="text-sm text-danger">{error.message}</p>}

          <Button className="w-full" disabled={!canCheck} onClick={handleCheck}>
            {isLoading ? (
              <>
                <Spinner size={16} /> Checking...
              </>
            ) : drugs.length > 1 ? (
              "Check medicines and interactions"
            ) : (
              "Look up medicine"
            )}
          </Button>
        </CardContent>
      </Card>

      {result && (
        <>
          <div className="space-y-3">
            {result.items.map((item) => (
              <MedicineCard
                key={item.input_name}
                item={item}
                web={webInfo[item.input_name]}
                onMore={loadWeb}
              />
            ))}
          </div>

          {result.items.length > 1 && (
            <Card>
              <CardHeader>
                <CardTitle className="text-base">Interactions</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                {result.matches.length === 0 ? (
                  <p className="text-sm text-ink-soft">
                    No interactions found in our reference list for these medicines. This does not
                    mean the combination is safe - it means it is not in this limited list.
                  </p>
                ) : (
                  <div className="space-y-3">
                    {result.matches.map((m, i) => (
                      <div
                        key={i}
                        className={`flex items-start gap-3 rounded-[var(--radius-control)] p-3 ${
                          m.severity === "MAJOR" ? "bg-danger-light" : "bg-warning-light"
                        }`}
                      >
                        <AlertTriangle
                          className={`mt-0.5 size-5 shrink-0 ${
                            m.severity === "MAJOR" ? "text-danger" : "text-warning"
                          }`}
                        />
                        <div>
                          <div className="flex flex-wrap items-center gap-2">
                            <p className="text-base font-medium text-ink">
                              {m.drug_a} + {m.drug_b}
                            </p>
                            <Badge variant={m.severity === "MAJOR" ? "danger" : "warning"}>
                              {m.severity === "MAJOR" ? "Major" : "Moderate"}
                            </Badge>
                          </div>
                          <p className="mt-1 text-sm text-ink-soft">{m.description}</p>
                        </div>
                      </div>
                    ))}
                  </div>
                )}

                {(result.unrecognized_drugs.length > 0 ||
                  result.not_interaction_checked.length > 0) && (
                  <div className="flex items-start gap-2 rounded-[var(--radius-control)] bg-[var(--color-mist)] p-3 text-sm text-ink-soft">
                    <ShieldAlert className="mt-0.5 size-4 shrink-0 text-ink-faint" />
                    <p>
                      Not checked for interactions (no data in our list, not confirmed safe):{" "}
                      <span className="font-medium">
                        {[...result.unrecognized_drugs, ...result.not_interaction_checked].join(", ")}
                      </span>
                    </p>
                  </div>
                )}
              </CardContent>
            </Card>
          )}

          <div className="flex items-start gap-3 rounded-[var(--radius-card)] border border-warning/40 bg-warning-light p-4">
            <ShieldAlert className="mt-0.5 size-5 shrink-0 text-warning" />
            <div className="space-y-2 text-sm text-ink">
              <p className="text-base font-medium">Warning</p>
              <p>
                This is general information, <strong>not medical advice</strong>. Do not start,
                stop, change or combine any medicine because of what you read here. Tell your
                doctor or pharmacist about every medicine you take, and about allergies,
                pregnancy, kidney or liver problems, and the age of the person taking it.
              </p>
              <p>
                If someone has trouble breathing, swelling of the face or lips, fainting, chest
                pain or has taken too much of a medicine, call <strong>112</strong> or go to the
                nearest hospital now.
              </p>
            </div>
          </div>

          <p className="text-sm text-ink-faint">{result.disclaimer}</p>
        </>
      )}
    </div>
  );
}
