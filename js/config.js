/* Site settings — edit these, no other code changes needed. */
window.NA_CONFIG = {
  // Where every form is delivered (FormSubmit.co — first submission sends an activation email to this address).
  formEmail: "jim@networkingaustin.com",

  // Stripe Payment Link for new members (initiation fee + monthly dues).
  // Create it in Stripe → Payment Links, set "After payment" to https://networkingaustin.com/join/welcome/
  // and paste the buy.stripe.com URL here. Leave "" to have Jim send the payment link manually.
  stripeMembershipLink: "",

  // Fallback when no upcoming breakfast is synced (js/events.js).
  eventbriteOrganizer: "https://www.eventbrite.com/o/networking-austin-77614695183",
  memberDirectory: "https://networkingaustin.peopleshowcase.com/showcase/"
};
