import { LegalPage, Section } from "@/components/LegalPage";
import { CONTACT_EMAIL, GOVERNING_CITY, OPERATOR_NAME, TERMS_VERSION } from "@/lib/legal";

export default function Terms() {
  return (
    <LegalPage title="Terms of Use" version={TERMS_VERSION}>
      <p>
        These terms apply to your use of Vaeda (also called MediAssist), provided by {OPERATOR_NAME}
        (&quot;we&quot;, &quot;us&quot;). By using Vaeda you agree to them.
      </p>

      <Section heading="1. What Vaeda is - and is not">
        <p>
          Vaeda is a symptom-triage and personal-health tool. It gives general information and
          suggests how urgently you may need care. <strong>It does not diagnose, prescribe or
          replace a doctor, pharmacist or emergency service.</strong> Results can be incomplete or
          wrong. Never delay or skip medical care because of something Vaeda showed you.
        </p>
      </Section>

      <Section heading="2. Emergencies">
        <p>
          If you or someone else may be in danger (for example chest pain, trouble breathing,
          severe bleeding, signs of stroke, suicidal thoughts), call <strong>112</strong> or go to
          the nearest hospital now. Do not use this app instead.
        </p>
      </Section>

      <Section heading="3. Who may use it">
        <p>
          You must be 18 or older. If you use Vaeda to help someone else (for example a family
          member), you confirm you are allowed to share their information.
        </p>
      </Section>

      <Section heading="4. AI results and medicine information">
        <p>
          Results are produced with the help of automated systems, including third-party AI
          services, and with a rule-based safety check. They can contain mistakes. Medicine
          overviews come from a short list we prepared and from public web sources; they may be
          incomplete, out of date, or not yet checked by a doctor or pharmacist. The interaction
          checker uses a small list of well-known interactions only: a combination that is not
          flagged is <strong>not confirmed safe</strong>. Always ask a pharmacist or doctor before
          starting, stopping or combining medicines.
        </p>
      </Section>

      <Section heading="5. Your account and content">
        <p>
          Keep your password private and tell us if you think someone else is using your account.
          You are responsible for what you submit. Do not submit unlawful content, other people&apos;s
          private information without their permission, or anything that tries to harm or overload
          the service.
        </p>
      </Section>

      <Section heading="6. Third-party services">
        <p>
          Vaeda relies on other services (for example cloud hosting, AI providers, OpenStreetMap
          for hospital search, and your phone&apos;s speech service). Their availability and terms
          are outside our control. See the Privacy Policy for what is shared with them.
        </p>
      </Section>

      <Section heading="7. Availability">
        <p>
          Vaeda may be slow, change, or be unavailable at times, especially because it runs on
          free-tier infrastructure. We do not promise uninterrupted service.
        </p>
      </Section>

      <Section heading="8. Limits of our responsibility">
        <p>
          To the extent the law allows, we are not responsible for decisions you make or harm that
          results from relying on Vaeda instead of professional medical advice, or for losses
          caused by service interruptions. Nothing in these terms limits rights you have under law
          that cannot be limited.
        </p>
      </Section>

      <Section heading="9. Changes">
        <p>
          We may update these terms. If a change matters, the app will ask you to accept the new
          version before you continue.
        </p>
      </Section>

      <Section heading="10. Law and contact">
        <p>
          These terms are governed by the laws of India, with courts in {GOVERNING_CITY}. Contact:{" "}
          {CONTACT_EMAIL}.
        </p>
      </Section>
    </LegalPage>
  );
}
