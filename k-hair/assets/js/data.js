/* ==========================================================================
   K-hair — catalogue (box, formules, livraison) et logique du diagnostic.
   Prix et contenus : INDICATIFS, à valider avec les coûts réels.
   ========================================================================== */
(function () {
  const BOXES = {
    boukl: {
      slug: "boukl", name: "Boukl", types: "3B · 3C", color: "#E3A21A", fg: "#2B1810",
      pitch: "Des boucles définies qui tiennent, même quand l'humidité monte.",
      for: "Boucles en spirale bien formées, qui frisottent vite à l'humidité et s'aplatissent sous des produits trop riches.",
      routine: ["Co-wash ou shampoing doux sans sulfates", "Leave-in léger en spray", "Crème coiffante définition", "Gel tenue anti-humidité", "Huile légère pour les pointes"],
      ritual: "Méthode LCG : leave-in, crème, gel, appliqués sur cheveux trempés."
    },
    ressort: {
      slug: "ressort", name: "Ressort", types: "4A · 4B", color: "#B3261E", fg: "#F6EEE2",
      pitch: "Des coils hydratés et souples, sans la sensation de cheveux qui boivent tout.",
      for: "Coils serrés en ressort, qui rétrécissent beaucoup au séchage et ont besoin d'hydratation profonde.",
      routine: ["Shampoing hydratant sans sulfates", "Masque profond hebdomadaire", "Leave-in crémeux", "Beurre coiffant", "Huile scellante"],
      ritual: "Méthode LOC : liquide, huile, crème, pour sceller l'hydratation."
    },
    zigzag: {
      slug: "zigzag", name: "Zigzag", types: "4B · 4C", color: "#2F5D3A", fg: "#F6EEE2",
      pitch: "Nourrir, protéger, retenir la longueur : la routine des cheveux les plus fragiles.",
      for: "Texture en Z très serrée, cheveux fins et fragiles, qui cassent vite et sèchent en quelques heures.",
      routine: ["Pré-poo à l'huile", "Shampoing crème doux", "Masque nourrissant", "Leave-in riche", "Beurre épais + huile de ricin"],
      ritual: "Méthode LOC + coiffures protectrices pour retenir la longueur."
    },
    timoun: {
      slug: "timoun", name: "Timoun", types: "Enfants", color: "#E07A5F", fg: "#2B1810",
      pitch: "Démêler sans larmes, hydrater sans alourdir : la box des petites têtes.",
      for: "Enfants de 3 à 12 ans, toutes textures. Formules douces, sans parfum agressif, faciles à utiliser pour les parents.",
      routine: ["Shampoing extra-doux", "Démêlant glissant", "Leave-in enfant", "Crème coiffante douce", "Accessoire (bonnet satin, élastiques sans métal…)"],
      ritual: "Routine en 3 étapes, 10 minutes, avec un guide illustré pour les parents."
    }
  };

  const PLANS = {
    essentiel:      { slug: "essentiel", name: "Essentiel", price: 29, items: "3 produits de ta routine", detail: "Le réassort de base, chaque mois." },
    rituel:         { slug: "rituel", name: "Rituel", price: 42, items: "4 produits + 1 découverte", detail: "Ta routine complète et une nouveauté à tester.", featured: true },
    "grand-rituel": { slug: "grand-rituel", name: "Grand Rituel", price: 59, items: "5 produits + 1 accessoire + 1 soin cuir chevelu", detail: "Tout, y compris le soin du cuir chevelu et un accessoire satin." }
  };

  const FREQUENCIES = {
    mensuel: { slug: "mensuel", name: "Chaque mois", factor: 1 },
    bimestriel: { slug: "bimestriel", name: "Tous les 2 mois", factor: 1 }
  };

  const DELIVERY = {
    relais: { slug: "relais", name: "Point relais en Martinique", price: 0, detail: "Offert" },
    domicile: { slug: "domicile", name: "À domicile en Martinique", price: 4.9, detail: "4,90 € / box" }
  };

  const COMMUNES = ["Ajoupa-Bouillon", "Basse-Pointe", "Bellefontaine", "Case-Pilote", "Ducos", "Fonds-Saint-Denis", "Fort-de-France", "Grand'Rivière", "Gros-Morne", "La Trinité", "Le Carbet", "Le Diamant", "Le François", "Le Lamentin", "Le Lorrain", "Le Marigot", "Le Marin", "Le Morne-Rouge", "Le Morne-Vert", "Le Prêcheur", "Le Robert", "Le Vauclin", "Les Anses-d'Arlet", "Les Trois-Îlets", "Macouba", "Rivière-Pilote", "Rivière-Salée", "Saint-Esprit", "Saint-Joseph", "Saint-Pierre", "Sainte-Anne", "Sainte-Luce", "Sainte-Marie", "Schœlcher"];

  const CURLS = [
    { v: "3B", label: "3B", hint: "Boucles en spirale, taille d'un marqueur" },
    { v: "3C", label: "3C", hint: "Boucles serrées, taille d'un crayon" },
    { v: "4A", label: "4A", hint: "Coils en ressort bien visibles" },
    { v: "4B", label: "4B", hint: "Texture en Z, boucles peu définies" },
    { v: "4C", label: "4C", hint: "Z très serré, fort rétrécissement" },
    { v: "?", label: "Je ne sais pas", hint: "On t'aide avec le nuancier" }
  ];

  const CONCERNS = {
    secheresse: "Sécheresse",
    casse: "Casse et longueur",
    frisottis: "Frisottis à l'humidité",
    definition: "Boucles pas assez définies",
    cuir: "Cuir chevelu (démangeaisons, pellicules)",
    pousse: "Pousse et densité"
  };

  /* Diagnostic → recommandation */
  function recommend(a) {
    // a = { curl, who, state, porosity, concern, style }
    let box;
    if (a.who === "enfant") box = "timoun";
    else if (a.curl === "3B" || a.curl === "3C") box = "boukl";
    else if (a.curl === "4A") box = "ressort";
    else if (a.curl === "4C") box = "zigzag";
    else if (a.curl === "4B") box = (a.porosity === "forte" || a.concern === "casse" || a.concern === "secheresse") ? "zigzag" : "ressort";
    else box = "ressort";

    let plan = "rituel";
    if (a.style === "minimal") plan = "essentiel";
    if (a.style === "complet" || a.concern === "cuir") plan = "grand-rituel";

    const tips = [];
    if (a.porosity === "faible") tips.push("Porosité faible : privilégie les textures légères (laits, gels) et applique sur cheveux tièdes pour que le soin pénètre.");
    if (a.porosity === "forte") tips.push("Porosité forte : scelle l'hydratation avec un beurre ou une huile (méthode LOC) et ajoute un soin protéiné une fois par mois.");
    if (a.porosity === "moyenne") tips.push("Porosité moyenne : bonne nouvelle, tes cheveux retiennent bien l'eau. Garde une routine simple et régulière.");
    if (a.state === "transition") tips.push("En transition : ta box contiendra un soin fortifiant pour la zone de démarcation, là où le cheveu casse le plus.");
    if (a.state === "protectrice") tips.push("Coiffures protectrices : on ajoute un spray hydratant pour le cuir chevelu sous les tresses ou les vanilles.");
    if (a.concern === "frisottis") tips.push("Frisottis : un gel à tenue forte appliqué sur cheveux trempés crée une « coque » qui protège de l'humidité.");
    if (a.concern === "cuir") tips.push("Cuir chevelu : la formule Grand Rituel inclut un soin purifiant ou apaisant chaque mois.");
    if (a.curl === "?") tips.push("Tu n'es pas sûre de ton type ? Pas grave : on affine avec toi après ta première box.");
    return { box: BOXES[box], plan: PLANS[plan], tips };
  }

  function priceFor(planSlug, deliverySlug) {
    const p = PLANS[planSlug] ? PLANS[planSlug].price : 0;
    const d = DELIVERY[deliverySlug] ? DELIVERY[deliverySlug].price : 0;
    return p + d;
  }
  const eur = (n) => n.toLocaleString("fr-FR", { style: "currency", currency: "EUR", minimumFractionDigits: n % 1 ? 2 : 0 });

  window.KHAIR = { BOXES, PLANS, FREQUENCIES, DELIVERY, COMMUNES, CURLS, CONCERNS, recommend, priceFor, eur };
})();
