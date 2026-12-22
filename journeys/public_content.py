"""Plain-language public information for the current planning-only service."""

POLICIES = {
    'privacy': {
        'title': 'Privacy policy', 'eyebrow': 'YOUR DATA, YOUR JOURNEY',
        'intro': 'Your travel plans can reveal personal preferences and future movements. Trailhatch is designed to keep them in your own account until you choose to share them.',
        'sections': [
            ('Information we collect', 'When you register, we collect your username, email address and a securely hashed password. Trip information includes your chosen destination, dates, party size, estimated budget, interests, accessibility preferences and notes. Contact requests include the details you submit.'),
            ('How information is used', 'We use account data to authenticate travelers and verify email ownership. Trip data is used to generate, edit, export and share your plans. Security counters help prevent abuse, and contact information helps us respond to requests.'),
            ('Email and security services', 'When configured for production, transactional email is delivered through Resend and Google reCAPTCHA verifies protected form submissions. These services process the information required for delivery and abuse prevention. Verification codes are hashed, expire after ten minutes and can be used once.'),
            ('Cookies and sessions', 'Trailhatch uses essential session and cross-site request forgery protection cookies. They support sign-in, form security and account access. The application does not include advertising or behavioral analytics trackers.'),
            ('Sharing and access', 'Your trips are restricted to your account and collaborators you authorize. Enabling a public link makes its itinerary and notes available to anyone with the link until you revoke it. Exported files are under your own control.'),
            ('Retention and requests', 'You can remove saved places and delete individual trips, including their revision history. Contact us to request account deletion or access to your personal information. Security records are retained only as needed for operational protection.'),
            ('Data protection', 'The application uses role-scoped access, protected sessions, input validation and encrypted connections in production. No online service can eliminate every security risk. Avoid putting payment card details, passport numbers or sensitive personal data into itinerary notes.'),
        ],
    },
    'terms': {
        'title': 'Terms of service', 'eyebrow': 'A FAIR WAY TO TRAVEL',
        'intro': 'Trailhatch helps you organize independent travel plans. These terms explain what the service provides and how it should be used.',
        'sections': [
            ('The planning service', 'Trailhatch provides destination information, illustrative price and weather ranges, preference-based itinerary suggestions, collaboration and exports. The application does not arrange reservations, transport, accommodation, insurance or travel payments.'),
            ('Your account', 'Use an email address you control, keep your password private and protect your account. Avoid impersonating other travelers or sharing another person’s personal information without permission.'),
            ('Travel decisions', 'Suggested costs, travel times and activities are estimates from a curated planning catalogue. Confirm availability, current prices, accessibility, transportation, local rules and travel conditions with the relevant operators before making a reservation.'),
            ('Acceptable use', 'Use the service for legitimate travel planning. Activities that compromise another account, attempt to bypass security measures, send unsolicited messages, overload the service or interfere with other travelers are prohibited.'),
            ('Your trip content', 'You retain responsibility for the content you save and share. Grant collaborators only the permissions they need. Public share links can be revoked, though recipients may retain copies of previously downloaded files.'),
            ('Availability and changes', 'The application is maintained as an evolving travel-planning project. Features, catalogue entries and availability may change, and plans can be exported for personal records.'),
            ('Questions and disagreements', 'Contact Trailhatch about account issues, accessibility, inaccurate content or concerns with these terms. Any mandatory rights under applicable law continue to apply.'),
        ],
    },
    'refund': {
        'title': 'Refund policy', 'eyebrow': 'CLEAR EXPECTATIONS',
        'intro': 'The current Trailhatch application is a free planning tool. It does not collect travel payments or sell bookings, tickets, subscriptions or paid itineraries.',
        'sections': [
            ('Trailhatch charges', 'There are no Trailhatch payment transactions to refund in the present application. Creating an account, exploring the catalogue and saving an itinerary do not create a paid travel reservation.'),
            ('Reservations made elsewhere', 'If you book a flight, accommodation, tour or another travel service with a third party, that provider manages your payment, cancellation, amendments and refund arrangements. Review its booking terms before paying.'),
            ('Estimated costs', 'Budgets displayed in Trailhatch are planning estimates, not invoices, price guarantees or offers to sell services. Actual travel costs may vary.'),
            ('Unexpected charge concerns', 'If you believe someone has represented a transaction as a Trailhatch charge, contact us with non-sensitive details. Avoid sending payment card numbers, passwords or verification codes.'),
        ],
    },
}
