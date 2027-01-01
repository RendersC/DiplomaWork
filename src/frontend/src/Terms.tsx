/**
 * The texts that the user accepts (FR-2) and the information about AI (NFR-16).
 * After a change of DataTerms, change CONSENT_VERSION in the backend: everybody accepts again.
 */
export function DataTerms() {
  return (
    <dl className="terms">
      <dt>Who processes the data</dt>
      <dd>
        The authors of the CariesScan student project: Nurassyl Adildabek and Alikhan Faizrakhman.
      </dd>
      <dt>What is stored</dt>
      <dd>
        Your e-mail, a protected form (hash) of your password, the photos you upload, their results
        and the dates of your actions. The names of your files are not stored.
      </dd>
      <dt>Why</dt>
      <dd>To analyse your photos and to show you the history. Photos are not used for training.</dd>
      <dt>How long</dt>
      <dd>
        Until you delete the analysis or the account, and at the latest until the project ends in
        2027.
      </dd>
      <dt>Who else gets the data</dt>
      <dd>Nobody. The data are not given to third parties, sent abroad or published.</dd>
      <dt>How to withdraw the consent</dt>
      <dd>Delete your account on the Account page. All your data are deleted with it.</dd>
    </dl>
  );
}

// Validation split, confidence threshold 0.18: ml/README.md. Replace after the final test (DIP-35).
export function AboutAi() {
  return (
    <>
      <p>
        The result is produced automatically by artificial intelligence (a neural network). No
        dentist checks it, and it makes mistakes.
      </p>
      <p>
        In a preliminary check on 931 photos it found 94 of every 100 labelled regions with caries
        (recall), and 71 of every 100 regions it marked were correct (precision). The final test is
        not done yet.
      </p>
      <p>
        It works best on photos of the chewing surfaces of the upper or lower teeth. On front and
        side photos it often misses caries.
      </p>
    </>
  );
}
