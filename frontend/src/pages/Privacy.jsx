import { LegalPage, Section } from "@/components/LegalPage";
import {
  CONTACT_EMAIL,
  GRIEVANCE_OFFICER,
  OPERATOR_NAME,
  PRIVACY_VERSION,
} from "@/lib/legal";

export default function Privacy() {
  return (
    <LegalPage title="Privacy Policy" version={PRIVACY_VERSION}>
      <p>
        This policy explains what personal data Vaeda (MediAssist) collects, why, who receives it,
        and your choices. The data controller is {OPERATOR_NAME}. Health information is sensitive,
        so please read it carefully.
      </p>

      <Section heading="1. What we collect">
        <ul className="list-disc space-y-1 pl-5">
          <li>Account details: name, email address and a hashed (not readable) password.</li>
          <li>
            Health information you choose to enter: symptoms, photos, age and gender, your health
            passport (for example blood group, conditions, allergies, medicines), documents you
            upload, reminders, and your analysis history.
          </li>
          <li>Medicine names you look up in the medicine checker.</li>
          <li>
            Location, only when you use hospital search in SOS and allow it. It is used for that
            search and is not saved by Vaeda.
          </li>
          <li>Microphone audio, only while you use the voice button and allow it.</li>
          <li>
            Technical data: your IP address (for rate limiting and security), and counts of how
            often AI services succeeded or failed (without your content).
          </li>
          <li>A record of when you accepted the Terms and this Policy, and which version.</li>
          <li>
            If you use the contact form: your name, email address and message, which are sent to us
            by email.
          </li>
        </ul>
        <p>You can use parts of the app (such as a symptom check) without an account; then your result is not saved to history.</p>
      </Section>

      <Section heading="2. Why we use it">
        <p>
          To give you symptom guidance and medicine information, to save your history and passport
          if you have an account, to send reminders you set, to keep the service secure, and to
          improve reliability. We do not sell your data and do not show advertising. We do not
          currently use analytics or advertising tools. (If that changes, this policy will be
          updated first, and optional analytics will run only if you agree.)
        </p>
      </Section>

      <Section heading="3. Who receives it">
        <ul className="list-disc space-y-1 pl-5">
          <li>
            <strong>AI services</strong> (currently Groq and Google Gemini; others may be added):
            receive the symptom text, photos and context needed to produce a result. Some free AI
            services may use submitted content to improve their products.
          </li>
          <li>
            <strong>Hosting and database</strong> providers (cloud servers and a managed database).
            Data may be stored or processed outside India.
          </li>
          <li>
            <strong>OpenStreetMap (Overpass)</strong>: receives coordinates for hospital search.
          </li>
          <li>
            <strong>Wikipedia and Google</strong>: may receive a medicine name when you use web
            lookup or open a Google search link.
          </li>
          <li>
            <strong>Your phone&apos;s speech service</strong> (for example Google): processes audio
            when you use voice input.
          </li>
        </ul>
        <p>We may also disclose data if the law requires it.</p>
      </Section>

      <Section heading="4. How long we keep it">
        <p>
          Account data, history, passport, documents and reminders are kept until you delete them
          or ask us to delete your account. Consent records are kept to show what you agreed to.
          Backups may take a short time to clear.
        </p>
      </Section>

      <Section heading="5. Your rights and choices">
        <p>
          You may ask to see, correct or delete your data, and you may withdraw your consent at any
          time. Withdrawing consent may mean we can no longer provide parts of the service. To
          make a request, email {CONTACT_EMAIL}. We will reply within a reasonable time.
        </p>
      </Section>

      <Section heading="6. Security">
        <p>
          Connections use HTTPS and passwords are stored hashed. No system is perfectly secure; if a
          breach affects you we will tell you as the law requires. Please do not upload documents
          you do not want stored.
        </p>
      </Section>

      <Section heading="7. Children">
        <p>Vaeda is for people aged 18 and over. We do not knowingly collect data from children.</p>
      </Section>

      <Section heading="8. Grievances and changes">
        <p>
          Complaints about how your data is handled can go to our Grievance Officer: {GRIEVANCE_OFFICER}.
          If we change this policy in a way that matters, the app will ask you to accept the new
          version.
        </p>
      </Section>
    </LegalPage>
  );
}
