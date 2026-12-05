/* ==========================================================================
   K-hair — RÉGLAGES À REMPLIR (un seul fichier à modifier)
   Voir README.md, section « Mise en service ».
   ========================================================================== */
window.KHAIR_CONFIG = {
  // 1) Brevo — URL « action » du formulaire Brevo (ex. https://xxxx.sibforms.com/serve/MUIF...)
  //    Laisser vide = mode démo : les inscriptions sont gardées dans le navigateur uniquement.
  brevoWaitlistAction: "",   // liste d'attente + diagnostic
  brevoPreorderAction: "",   // pré-commandes d'abonnement (peut être le même formulaire)

  // 2) Stripe — liens de paiement (Payment Links) par formule. Laisser vide = pré-commande sans paiement.
  //    Clé = "<box>-<formule>-<frequence>"  ex. "boukl-rituel-mensuel"
  //    Astuce : un seul lien par formule suffit au début, ex. "*-rituel-mensuel".
  stripeLinks: {
    // "*-essentiel-mensuel": "https://buy.stripe.com/...",
    // "*-rituel-mensuel": "https://buy.stripe.com/...",
    // "*-grand-rituel-mensuel": "https://buy.stripe.com/...",
  },

  // 3) Offre de lancement affichée sur la liste d'attente (à valider avant publication)
  founders: {
    enabled: true,
    count: 100,
    text: "Les 100 premières inscrites reçoivent leur 1re box à −50 % et gardent le tarif fondatrice tant qu'elles restent abonnées."
  },

  // 4) Contact
  instagram: "https://www.instagram.com/",   // à remplacer par le compte K-hair
  whatsapp: "",                               // ex. "596696000000" (format international sans +)
  email: "bonjou@k-hair.example"              // à remplacer
};
