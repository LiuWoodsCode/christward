from functools import lru_cache

from profiles import kjv_books


# Each guide contains original practical advice and optional links for further reading.
GUIDES = (
    ("How-tos", (
        ("pray", "How to pray", "Learn how to speak with God through personal prayer.", (
            ("Find a place to pray", "Find a quiet, comfortable place where you can focus on God. You can pray anywhere, including in your bedroom, outdoors, or while traveling. You do not need to be inside a church."),
            ("Prepare yourself", "Sit, stand, kneel, or bow your head. You may close your eyes and fold your hands to help yourself concentrate, but neither is required. Take a moment to settle your thoughts."),
            ("Begin your prayer", "Address God by saying something such as 'Dear God,' 'Heavenly Father,' or 'Lord Jesus.' You may speak aloud, whisper, or pray silently in your mind."),
            ("Praise and thank God", "Acknowledge God's love, goodness, and mercy. Thank Him for specific blessings in your life, such as another day, food, friendship, or something that brought you happiness."),
            ("Ask for forgiveness", "If you have sinned or caused harm, acknowledge what you have done. Ask God to forgive you and help you make better choices. Be sincere rather than simply repeating words."),
            ("Share your needs and feelings", "Tell God what is happening in your life. Share your fears, hopes, questions, struggles, and desires. Ask for guidance, strength, comfort, or whatever you need. You do not need to hide your emotions from God."),
            ("Pray for others", "Ask God to help, protect, comfort, or guide other people. You can pray for friends, family, strangers, people who are suffering, and even those with whom you disagree."),
            ("Spend time in reflection", "Remain quiet for a moment. Reflect on your prayer, God's teachings, or a passage of Scripture. Do not feel pressured to hear a voice or experience a particular feeling."),
            ("Close your prayer", "Many Christians conclude their prayers by saying 'In Jesus' name, Amen.' The word 'Amen' expresses agreement or affirmation. You may then open your eyes or return to your activities."),
            ("Example prayer", "Dear Heavenly Father, thank You for Your love and for the blessings You have given me. Please forgive me for my sins and guide me toward what is right. Give me strength when I struggle, comfort those who are suffering, and help me show kindness to others. In Jesus' name, Amen."),
            ("Make prayer a regular practice", "Try praying after waking up, before meals, before sleeping, or whenever you feel the need. There is no required length or number of daily prayers for Christians generally. Focus on sincerity rather than perfection."),
        ), ("mt:6:6", "mt:6:9", "fp:4:6")),
        ("repent", "How to repent", "Seek God's forgiveness and sincerely turn away from sin.", (
            ("Recognize the sin", "Reflect on your thoughts, words, and actions. Identify where you have acted against God's teachings, harmed another person, or failed to act with love and honesty."),
            ("Approach God in prayer", "Find a comfortable place to pray. Address God and tell Him that you wish to confess your sins and seek His forgiveness."),
            ("Confess what you have done", "Describe your wrongdoing honestly and specifically. Do not deliberately minimize it, blame others, or make excuses. Acknowledge your responsibility before God."),
            ("Express sincere repentance", "Tell God that you are sorry for what you have done and that you wish to turn away from the behavior. Repentance involves a sincere desire to change, not merely a fear of consequences."),
            ("Ask for forgiveness", "Ask God to forgive your sins through Jesus Christ. Ask for the wisdom, strength, and patience needed to avoid repeating them."),
            ("Make amends", "If your actions harmed another person, make an appropriate effort to repair the harm. Apologize sincerely, return what you took, correct false statements, or otherwise take responsibility. Respect the person's safety and boundaries."),
            ("Turn away from the behavior", "Identify what led you to sin and consider how you can respond differently in the future. Change harmful habits, avoid unnecessary temptation, and seek support when needed."),
            ("Receive God's forgiveness", "Trust in God's mercy and His promise of forgiveness. You do not need to punish yourself or repeatedly confess the same wrongdoing merely because you continue to feel guilty."),
            ("Consider confession through your church", "Some Christian traditions, particularly Catholicism and Orthodoxy, practice sacramental confession with a priest. Follow the teachings of your denomination if applicable, and seek guidance from a trusted religious leader when needed."),
            ("Example prayer of repentance", "Heavenly Father, I acknowledge that I have sinned. I am sorry for what I have done and for any harm I have caused. Please forgive me through Jesus Christ. Help me turn away from sin, repair the harm I have caused, and live according to Your teachings. Thank You for Your mercy and love. In Jesus' name, Amen."),
            ("Continue growing", "Repentance is an ongoing part of Christian life. If you make another mistake, return to God sincerely and continue working toward change. Spiritual growth does not require immediate perfection."),
        ), ("1jo:1:9", "lc:19:8", "pv:28:13")),
        ("worship", "How to worship", "Honor God through prayer, praise, Scripture, music, and everyday life.", (
            ("Prepare a place for worship", "Choose a place where you can dedicate your attention to God. This may be a church, your bedroom, or another comfortable location. A Bible, cross, or worship music may help you focus, but these are not required."),
            ("Begin with prayer", "Address God and tell Him that you wish to spend time honoring Him. Ask for guidance and help in focusing your thoughts on His presence and teachings."),
            ("Praise God", "Speak or sing words that acknowledge God's goodness, holiness, mercy, and love. You can use your own words, read a Psalm aloud, or sing a Christian hymn."),
            ("Sing worship music", "Choose a hymn or Christian worship song and sing along, listen quietly, or play an instrument. Focus on the meaning of the words rather than the quality of your singing. Musical ability is not a requirement for worship."),
            ("Read Scripture", "Open a Bible and select a passage to read. The Psalms are particularly suitable for worship. Read slowly and reflect on what the passage teaches about God and your relationship with Him."),
            ("Express gratitude", "Thank God for His love, mercy, creation, and the blessings in your life. You may express gratitude through spoken prayer, writing, music, or artwork."),
            ("Use physical expressions if desired", "You may stand, kneel, bow your head, raise your hands, or make the sign of the cross according to your beliefs and church tradition. These gestures can express reverence, but their use varies among Christian denominations."),
            ("Spend time in quiet reflection", "Set aside a few moments without music or speaking. Reflect on God's character, the Scripture you have read, and how you can apply His teachings to your life."),
            ("Conclude with prayer", "Thank God for the opportunity to worship Him. Ask for help carrying His teachings into your everyday life. You may conclude by saying 'In Jesus' name, Amen.'"),
            ("Participate in church services", "If you are able, attend a church service where you can worship alongside other Christians. Participate in prayers, hymns, Scripture readings, and sermons. Follow your church's teachings concerning Communion and other sacraments."),
            ("Worship through everyday actions", "Worship is not limited to religious services. Honor God through kindness, honesty, generosity, creativity, compassion, and service to others. You can dedicate ordinary activities to God by performing them with love and integrity."),
            ("Example prayer of worship", "Heavenly Father, I praise You for Your goodness, mercy, and everlasting love. Thank You for the beauty of Your creation and for the gift of Jesus Christ. May my thoughts, words, and actions honor You. Help me live according to Your teachings and share Your love with others. In Jesus' name, Amen."),
        ), ("jo:4:23", "rm:12:1", "cl:3:16")),
    )),
    ("Things to say", (
        ("when-pressured", "When someone pressures you to sin", "Set a clear boundary and have a way to leave.", (
            ("Give a clear answer", "Try “No, I’m not doing that” or “That goes against what I believe.” A short answer is enough."),
            ("Offer another plan", "If you want to stay connected, try “I’m happy to hang out, but let’s do something else.”"),
            ("If the pressure continues", "Say “I’ve answered. I’m leaving now.” Move to a place you feel safe and reach out to someone you trust if you need help."),
        ), ("pv:1:10", "1co:10:13", "2tm:2:22")),
        ("when-apologizing", "When you need to apologize", "Take responsibility and make room for the other person’s response.", (
            ("Name the action and its impact", "Try “I’m sorry I spoke to you that way. It was unfair, and it hurt you.” Be specific about what you actually did."),
            ("Offer a repair", "Try “I’ll correct what I told them” or “Next time I’ll ask before sharing that.” Give the person time to respond."),
        ), ("mt:5:23", "tg:5:16", "ef:4:32")),
        ("when-someone-is-hurting", "When someone is hurting", "Offer presence, prayer, and practical help.", (
            ("Start by listening", "Try “I’m here if you want to talk.” Give them room to name what hurts before you offer advice or explanations."),
            ("Offer something specific", "Try “Would you like me to pray with you?” or “Could I bring dinner on Thursday?” Respect their answer and follow through if they accept."),
        ), ("rm:12:15", "gl:6:2", "tg:1:19")),
    )),
    ("Everyday prayers", (
        ("everyday-prayers", "Prayers for ordinary days", "Short prayers you can use or adapt throughout the day.", (
            ("Morning", "God, thank you for this day. Give me patience with the people I meet and wisdom for the decisions ahead. Help me notice who needs my attention. Amen."),
            ("Before a meal", "God, thank you for this food and for the people who made it possible. Help me share what I have with those who need it. Amen."),
            ("When I’m anxious", "Jesus, I’m worried and I don’t know how this will turn out. Help me take the next faithful step and ask for help where I need it. Amen."),
            ("When I’ve done wrong", "God, I’m sorry for what I did. Help me tell the truth, make things right where I can, and choose differently next time. Amen."),
            ("At night", "God, thank you for what was good today. Give me courage to face what I left unfinished and let me rest in your care. Amen."),
        ), ("sl:5:3", "1ts:5:18", "1pe:5:7", "sl:4:8")),
    )),
    ("Evangelism", (
        ("share-your-faith", "How to share your faith", "Have an honest conversation about Jesus with respect for the other person.", (
            ("Ask if they’re open to it", "You could say “Would you like to hear why I follow Jesus?” If they say no, respect their answer."),
            ("Explain what you believe", "Christians believe Jesus died and rose again, and that through him God offers forgiveness and new life. Share what that means to you in plain language."),
            ("Leave room for questions", "Listen to their response. If you’re unsure about something, say so. If they’re interested, offer to read a Gospel together or invite them to church."),
        ), ("1pe:3:15", "1co:15:3", "cl:4:5")),
                ("faith-through-work", "How to spread Christianity through your work and hobbies",
         "Discover how to glorify God, proclaim the Gospel, and lead people toward Jesus Christ through your talents, profession, interests, and everyday activities, even when it seems impossible.", (
            ("God can use what you already do",
             "You do not need to become a pastor, missionary, theologian, or full-time Christian content creator to spread Christianity. God can use your existing abilities, interests, and opportunities to introduce others to Jesus Christ.<br><br>"
             "Whether you write software, draw fictional characters, repair computers, compose music, design clothing, play video games, or work an ordinary job, your abilities can become instruments for sharing the Gospel.<br><br>"
             "<strong>Do not assume that your interests are too ordinary, unusual, technical, or unrelated to Christianity for God to use them.</strong> Ask Him to show you how your abilities can serve His kingdom."),

            ("Understand what you are sharing",
             "The central message of Christianity is the Gospel of Jesus Christ. Humanity has sinned, but God loves us and offers forgiveness and salvation through Jesus, who died for our sins and rose again. Through faith in Him, we can receive forgiveness and new life.<br><br>"
             "Kindness, generosity, and compassion demonstrate Christian teachings, but people may not recognize their connection to Jesus unless you communicate it. Where appropriate, identify Christ as the source of your hope and explain why you follow Him.<br><br>"
             "<em>Jesus Christ is not merely an inspiration for Christian work. He is at the heart of the message Christians are called to share.</em>"),

            ("Dedicate your abilities to God",
             "Before beginning a project, pray and ask God to guide your creativity, decisions, and intentions. Ask Him to help you create something that honors Him and encourages others to seek Jesus.<br><br>"
             "You can dedicate a drawing, program, song, story, business, or entire creative practice to God. This does not require a public ceremony. You can simply tell Him in prayer that you wish to use your abilities for His glory.<br><br>"
             "Consider keeping a personal reminder near your workspace, such as Colossians 3:23 or the words <em>For the glory of God.</em>"),

            ("Find opportunities within your existing interests",
             "Think about what you already create, what communities you participate in, and what people encounter through your work. Consider where you could naturally introduce Scripture, Christian symbolism, a testimony, or an invitation to learn about Jesus.<br><br>"
             "An artist might create a Christian illustration. A programmer might build a Bible application. A musician might compose a song about salvation. A gamer might organize a voluntary Christian gaming community.<br><br>"
             "You do not have to abandon your interests to serve God. Your familiarity with a particular subject or community may help you communicate Christianity in a way that others can understand."),

            ("If you are an artist or illustrator",
             "Use your artwork to communicate the love, mercy, holiness, and saving power of Jesus Christ. Illustrate biblical events, create visual interpretations of Scripture, or depict the hope and transformation that come through faith.<br><br>"
             "<strong>Explicit Christian artwork:</strong> Draw Jesus welcoming someone who feels rejected, illustrate the empty tomb, create a depiction of the Good Shepherd, or make an illustration centered on John 3:16.<br><br>"
             "<strong>Character artwork:</strong> Draw your original characters wearing crosses, reading Scripture, praying, attending church, or expressing their faith through clothing and accessories.<br><br>"
             "<strong>Everyday artwork:</strong> Create drawings featuring messages such as <em>Jesus loves you</em>, <em>Saved by grace</em>, or <em>There is hope in Christ.</em> Share them as wallpapers, prints, stickers, or social media posts.<br><br>"
             "You can also explain the Christian inspiration behind your artwork in its description and provide a Scripture reference for viewers who want to explore the message."),

            ("If you draw fan art or create original characters",
             "Your interest in fictional worlds and characters can coexist with your Christian faith. Create original characters whose relationship with Jesus influences their decisions, relationships, and personal growth.<br><br>"
             "Draw characters praying during difficult moments, wearing Christian accessories, sharing Scripture, or learning about forgiveness and grace. You could create an alternate-universe story in which a character explores Christianity or discovers hope through faith.<br><br>"
             "When creating fan art, distinguish your own interpretation from the original creator's canon. You can express your beliefs through your interpretation without claiming that the original work endorses Christianity.<br><br>"
             "Consider creating a Christian original character who expresses faith through a distinctive visual style, rather than assuming Christian characters must all look or behave alike."),

            ("If you enjoy graffiti, lettering, or street art",
             "Create bold, expressive artwork proclaiming Jesus Christ. Christian art does not need to follow traditional church aesthetics. Graffiti lettering, neon colors, streetwear imagery, and experimental typography can communicate the Gospel in distinctive ways.<br><br>"
             "Design pieces featuring <em>Jesus Saves</em>, <em>Christ Is King</em>, <em>God Is Love</em>, <em>He Is Risen</em>, or a short Scripture passage. Create Christian sticker designs, sketchbook pieces, digital murals, or artwork for authorized public spaces.<br><br>"
             "You could develop a recognizable Christian street-art style that combines biblical messages with your own artistic identity.<br><br>"
             "Use property you own or surfaces where you have permission to create. Sharing the Gospel does not require damaging someone else's property."),

            ("If you are a graphic designer",
             "Use typography, composition, color, and visual communication to make Christian messages accessible and memorable. Create designs that encourage people to pray, read Scripture, and learn about Jesus Christ.<br><br>"
             "Design Gospel-centered posters, Christian wallpapers, church branding, Bible verse cards, evangelism leaflets, social media graphics, clothing designs, and printable prayer guides.<br><br>"
             "Experiment with contemporary styles such as cyberpunk, vaporwave, minimalism, pixel art, streetwear, retro computing, or futuristic interfaces. Christianity is not restricted to a particular visual aesthetic.<br><br>"
             "Consider publishing a collection of freely reusable Christian graphics so that other believers can share the Gospel through their own projects."),

            ("If you are a writer or author",
             "Use written language to communicate the Gospel clearly, thoughtfully, and sincerely. Write devotionals, Christian essays, testimonies, prayer collections, apologetics articles, or accessible explanations of biblical teachings.<br><br>"
             "Write fiction that explores forgiveness, sacrifice, repentance, redemption, and the hope found in Christ. You can include Christian characters whose faith is an important and believable part of their lives.<br><br>"
             "Consider writing a story about someone discovering Christianity, returning to God after losing faith, or learning to trust Jesus during hardship.<br><br>"
             "You can also dedicate a book to God, include an appropriate Scripture quotation in its opening pages, or explain your Christian inspiration in an author's note."),

            ("If you are a poet or lyricist",
             "Write poetry that expresses your relationship with Jesus, your gratitude for salvation, your struggles with faith, or your trust in God's mercy.<br><br>"
             "Explore subjects such as the crucifixion, resurrection, forgiveness, prayer, spiritual renewal, and the beauty of God's creation. You can write joyful praise, honest lament, or reflections on difficult experiences.<br><br>"
             "Publish your poetry as text, spoken-word recordings, illustrated pieces, or small printable collections. Consider pairing each poem with a relevant Bible passage so readers can explore its Christian foundation."),

            ("If you are a programmer or software developer",
             "Programming provides many opportunities to spread Christianity. Software can make Scripture, prayer, Christian education, and Gospel-centered resources available to people around the world.<br><br>"
             "<strong>Build Christian applications:</strong> Create Bible readers, verse search engines, prayer journals, Scripture memorization tools, devotional applications, Bible study software, or interactive introductions to Christianity.<br><br>"
             "<strong>Develop Christian infrastructure:</strong> Build Scripture APIs, searchable Bible databases, church management tools, accessible religious websites, or open-source libraries that help other developers create Christian software.<br><br>"
             "<strong>Express your faith in personal projects:</strong> Include a Bible verse in your README, add a Christian dedication to your documentation, display an optional Gospel link in an About screen, or explain how your faith motivates your work.<br><br>"
             "<strong>Example dedication:</strong> <em>This project is dedicated to the glory of God. Jesus Christ is my Lord and Savior. If you would like to learn about the hope found in Him, consider reading the Gospel of John.</em><br><br>"
             "Keep Christian expression transparent and appropriate to the project. Do not secretly modify another person's software or make unrelated functionality depend on religious participation."),

            ("If you develop command-line tools or operating systems",
             "Even highly technical software can provide opportunities for Christian expression. You might assume that a command-line utility, operating system, file manager, or system administration tool has nothing to do with Christianity, but personal projects can reflect their creator's faith.<br><br>"
             "Create an optional daily Scripture command, a terminal-based Bible reader, a Christian shell theme, or a desktop widget displaying Bible verses. Include a Christian dedication in your project's documentation or an optional message in its About information.<br><br>"
             "A personal operating system distribution could offer Christian wallpapers, a Bible application, or an optional devotional utility. A shell profile could display an encouraging Scripture passage when you begin your day.<br><br>"
             "For example, a command named <strong>Get-DailyVerse</strong> could retrieve a Scripture passage, while a command named <strong>Get-Gospel</strong> could display a short explanation of salvation through Jesus Christ.<br><br>"
             "Give users control over religious features, particularly when your software serves a general audience."),

            ("If you contribute to open-source software",
             "Open-source development allows you to serve others through freely available tools and shared knowledge. You can dedicate your own repositories to God, publish Christian software under an open-source license, or collaborate with developers building resources for churches and ministries.<br><br>"
             "Consider creating a collection of Christian software projects, contributing accessibility improvements to Bible applications, or developing tools that help distribute Scripture in different languages.<br><br>"
             "Your personal developer profile can include a statement such as <em>Creating software for the glory of God</em>, accompanied by a link to a Christian resource.<br><br>"
             "When contributing to someone else's repository, respect its purpose, contribution guidelines, and maintainers. Your honesty, patience, generosity, and willingness to help can also demonstrate the character of Christ."),

            ("If you work in information technology or system administration",
             "Use your technical knowledge to support churches, Christian organizations, missionaries, and individuals who need help accessing Christian resources.<br><br>"
             "Volunteer to maintain a church website, configure livestreaming equipment, secure a ministry's network, set up reliable backups, or help someone install a Bible application.<br><br>"
             "You could host an online Bible library, operate a Christian community server, create a self-hosted devotional service, or publish technical tutorials that help churches manage their own infrastructure.<br><br>"
             "If you maintain personal servers or a home lab, consider dedicating part of that infrastructure to making the Gospel more accessible. Even a small server can host resources that introduce someone to Jesus."),

            ("If you work in cybersecurity",
             "Use your understanding of security to protect people and organizations from harm. Churches and Christian charities often need help securing their websites, accounts, networks, and sensitive information.<br><br>"
             "Develop educational resources for Christian organizations, volunteer to review their security practices with permission, or create tools that help ministries protect the people they serve.<br><br>"
             "In your personal technical writing, you may explain how your Christian faith motivates honesty, responsible disclosure, and concern for others.<br><br>"
             "Let your commitment to Jesus be reflected in how you handle access, vulnerability research, confidentiality, and the trust people place in you."),

            ("If you are a web developer or webmaster",
             "Create websites that introduce people to Christianity, explain the Gospel, provide access to Scripture, or answer common questions about following Jesus.<br><br>"
             "Build a website with sections such as <em>Who is Jesus?</em>, <em>What is the Gospel?</em>, <em>How do I pray?</em>, and <em>Where should I begin reading the Bible?</em><br><br>"
             "On your personal website, you could include a faith page, a Christian statement in your biography, a Scripture quotation in the footer, or an optional link inviting visitors to explore Christianity.<br><br>"
             "Make Christian websites accessible, mobile-friendly, easy to navigate, and welcoming to people who have never attended church. A well-designed introduction to Jesus can help someone who is curious but unsure where to begin."),

            ("If you work with artificial intelligence",
             "Use artificial intelligence responsibly to help people explore Christianity, access Scripture, and understand Christian teachings.<br><br>"
             "You could develop a Bible search assistant, a Scripture reference tool, a Christian educational chatbot, or an application that helps users organize their Bible study notes.<br><br>"
             "Use AI to assist with translating Christian educational material, creating accessible explanations, generating design concepts, or organizing large collections of religious resources.<br><br>"
             "Verify Scripture quotations and theological claims against reliable sources. Do not present generated statements as direct messages from God or treat an AI system as a replacement for Scripture, prayer, or trustworthy spiritual guidance."),

            ("If you are a game developer",
             "Video games can communicate Christian teachings through storytelling, exploration, dialogue, music, and meaningful choices. You can create experiences that introduce players to the Gospel or encourage them to reflect on faith.<br><br>"
             "Develop a game inspired by biblical events, an interactive journey through the life of Jesus, or a narrative about someone discovering God's grace.<br><br>"
             "Create a fictional world where Christian characters pray, read Scripture, worship God, and discuss their beliefs naturally. Explore themes of redemption and forgiveness while making their connection to Christianity clear where appropriate.<br><br>"
             "You could also include an optional Christian dedication in the credits, a Scripture-inspired achievement, a church environment, or a resource page for players interested in the Christian inspiration behind your game.<br><br>"
             "Be transparent about explicitly Christian games and allow players to engage with optional religious material voluntarily."),

            ("If you create game modifications or custom content",
             "Create Christian texture packs, character skins, custom maps, decorative objects, or game modifications that interested players can install voluntarily.<br><br>"
             "Build a church in a sandbox game, recreate a biblical location, design a Christian character outfit, or create a virtual exhibition featuring Scripture and Gospel-centered artwork.<br><br>"
             "You could publish a Christian-themed resource pack containing crosses, Bible verse artwork, worship music where licensing permits, or Christian decorative designs.<br><br>"
             "Respect server rules, game licenses, and other players' creations. Do not alter shared spaces or other people's installations without permission."),

            ("If you are a musician or composer",
             "Music can communicate the Gospel through words, emotion, melody, and atmosphere. Write songs praising Jesus, celebrating His resurrection, expressing gratitude for salvation, or encouraging listeners to trust God.<br><br>"
             "Christian music can exist in nearly any musical genre. Rock, metal, electronic music, hyperpop, breakcore, hip-hop, ambient music, orchestral music, and experimental genres can all carry Christian messages.<br><br>"
             "Compose a song about grace, produce an instrumental inspired by a Psalm, create an electronic arrangement of a hymn, or write an album exploring the journey from doubt to faith.<br><br>"
             "If your music is instrumental, explain its Christian inspiration in the track description, album notes, title, or accompanying artwork.<br><br>"
             "You do not need to imitate conventional worship music to create something that glorifies God."),

            ("If you are a singer or performer",
             "Use your voice and performance abilities to proclaim the goodness of God. Sing hymns, perform original Christian songs, or share music that communicates the hope found in Jesus.<br><br>"
             "Where appropriate, explain the Christian meaning behind a song before performing it. You might share a brief testimony about how prayer, Scripture, or your relationship with Jesus inspired your music.<br><br>"
             "You can also perform at churches, Christian gatherings, charity events, or online concerts. If performing in a general setting, respect the agreed purpose of the event and the expectations of its organizers.<br><br>"
             "Your voice does not need to be perfect. Offer your abilities to God sincerely rather than measuring their worth solely by applause or popularity."),

            ("If you are a photographer",
             "Use photography to reflect on God's creation, document Christian life, and communicate biblical messages visually.<br><br>"
             "Photograph landscapes alongside Scripture about creation, capture church architecture, document voluntary Christian community events, or create portraits exploring personal testimonies of faith.<br><br>"
             "Combine photographs with verses about hope, peace, forgiveness, or God's love. Create a photographic series inspired by the Psalms or the teachings of Jesus.<br><br>"
             "Respect the privacy and consent of people you photograph, particularly when documenting worship, prayer, or personal experiences."),

            ("If you are a filmmaker or animator",
             "Create films, animations, and short videos that communicate Christianity through compelling stories and clear explanations.<br><br>"
             "Animate a biblical parable, create a short film about forgiveness through Christ, produce a documentary about someone's Christian testimony, or make an accessible video explaining the death and resurrection of Jesus.<br><br>"
             "You could create a recurring animated character who answers questions about Christianity, explores Scripture, or demonstrates how prayer fits into everyday life.<br><br>"
             "Include relevant Scripture references and distinguish biblical accounts from fictional adaptations. Give viewers a practical next step, such as reading a Gospel or exploring a Christian resource."),

            ("If you are a content creator or streamer",
             "Use your platform to speak openly about your faith and introduce interested viewers to Jesus Christ.<br><br>"
             "Create occasional videos about your relationship with God, explain a Bible verse that matters to you, share your testimony, or host a voluntary discussion about Christianity.<br><br>"
             "Even if your main content focuses on gaming, technology, art, music, or entertainment, your profile can identify you as a Christian. You could include a Christian resource in your channel description, display a Scripture-inspired overlay, or publish a dedicated faith-related video.<br><br>"
             "When viewers ask about your faith, answer sincerely. Avoid turning every unrelated interaction into an unwanted religious discussion, but do not assume that Christianity must remain completely absent from your public identity."),

            ("If you are a blogger or journalist",
             "Write about Christianity, explain biblical teachings, discuss misconceptions about the faith, or publish interviews with Christians about their experiences.<br><br>"
             "A personal blog can include a dedicated Christianity category alongside technology, entertainment, art, or other interests. Publish articles explaining the Gospel, describing how to begin praying, or discussing what following Jesus means in everyday life.<br><br>"
             "If you operate a news publication, distinguish reporting from religious opinion or commentary. Accuracy and honesty are important expressions of Christian integrity.<br><br>"
             "Consider creating a permanent resource page that introduces readers to Jesus and provides links to Scripture."),

            ("If you enjoy podcasts or audio production",
             "Create audio resources that help people hear and understand the Gospel. Record Scripture readings, produce Christian discussions, interview believers about their testimonies, or create short audio devotionals.<br><br>"
             "You could produce a podcast answering questions from people exploring Christianity, explaining biblical passages, or discussing how faith relates to technology, creativity, relationships, and everyday life.<br><br>"
             "If your existing podcast covers unrelated subjects, consider an occasional clearly identified episode discussing your faith and why Jesus matters to you.<br><br>"
             "Provide transcripts where possible so people who cannot listen can still access the message."),

            ("If you enjoy electronics, robotics, or engineering",
             "Use your technical creativity to develop physical tools that communicate or support Christianity.<br><br>"
             "Build a small electronic display that shows daily Bible verses, a dedicated Scripture-reading device, a programmable Christian LED sign, or a physical prayer reminder.<br><br>"
             "Create accessible devices that help people with disabilities read Scripture, participate in worship, or communicate during church services.<br><br>"
             "You could design a microcontroller project that displays an encouraging verse each morning or publish instructions so other Christians can build their own.<br><br>"
             "Consider dedicating personal engineering projects to God and explaining that dedication in their documentation."),

            ("If you enjoy 3D printing or model making",
             "Create physical objects that communicate Christian messages or help people practice their faith.<br><br>"
             "Design crosses, Scripture plaques, Christian keychains, Bible stands, prayer reminder tokens, or decorative models inspired by biblical events.<br><br>"
             "Publish freely available model files so other people can print Christian objects for themselves, their churches, or voluntary evangelism activities.<br><br>"
             "You could design a small object featuring the words <em>Jesus loves you</em> and give it to someone who welcomes it, or create a detailed model of a biblical location for educational use."),

            ("If you enjoy fashion or clothing design",
             "Use clothing to express your relationship with Jesus Christ. Design shirts, hoodies, jackets, hats, patches, and accessories featuring Christian messages, Scripture, or recognizable symbols of faith.<br><br>"
             "Create designs that fit your own style, whether that is alternative fashion, streetwear, punk, minimalist clothing, colorful fashion, or another aesthetic.<br><br>"
             "Messages such as <em>Jesus Is Lord</em>, <em>Saved by Grace</em>, and <em>Faith in Christ</em> can become visible expressions of your beliefs.<br><br>"
             "A Christian design can also provide a natural conversation starter. If someone asks what your clothing means, explain your faith sincerely and offer to discuss it further if they are interested."),

            ("If you enjoy stickers, badges, or personal customization",
             "Decorate your personal belongings with Christian messages. Your laptop, notebook, phone case, water bottle, instrument, or other possessions can express your faith alongside your other interests.<br><br>"
             "Create a Christian sticker collection featuring crosses, Bible references, Gospel messages, or encouraging reminders such as <em>Pray without ceasing</em> and <em>Jesus loves you.</em><br><br>"
             "You could design a sticker featuring a short explanation of the Gospel or a clearly labeled QR code linking to an introduction to Christianity.<br><br>"
             "Christian expression can coexist with fandom artwork, technology logos, personal designs, and other decorations. You do not have to remove everything unrelated to Christianity to make your faith visible."),

            ("If you enjoy crafts, sewing, or woodworking",
             "Create handmade objects that communicate Scripture and Christian encouragement.<br><br>"
             "Embroider Bible verses, make Christian bracelets, carve wooden crosses, create decorative Scripture signs, sew Christian patches, or design handmade prayer journals.<br><br>"
             "Give these objects as gifts to people who would appreciate them, sell them as clearly identified Christian products, or donate them to a church or ministry.<br><br>"
             "A handmade object can carry a personal message about God's love and provide someone with a lasting reminder of Jesus."),

            ("If you enjoy cooking or baking",
             "Use hospitality to demonstrate the love of Christ and create opportunities for voluntary Christian fellowship.<br><br>"
             "Prepare meals for people in need, organize a church meal, bake goods for a Christian charity event, or invite friends to a clearly described dinner and Bible study.<br><br>"
             "You could create Scripture-inspired recipe cards, a Christian hospitality blog, or a collection of meals accompanied by prayers and devotional reflections.<br><br>"
             "When providing food to someone who needs it, give freely. Do not require them to pray, attend church, or listen to a Gospel presentation before receiving help."),

            ("If you enjoy gardening or spending time outdoors",
             "Use your appreciation for nature to reflect on God's creation and communicate biblical teachings.<br><br>"
             "Create a Scripture-inspired garden, design plant markers featuring Bible verses, or share photographs accompanied by reflections on God's creation.<br><br>"
             "Organize a voluntary outdoor prayer gathering, create a devotional guide for nature walks, or donate produce to people who need food.<br><br>"
             "Jesus often used familiar images from nature, including seeds, trees, birds, and harvests, to communicate spiritual truths. Your interest in nature can provide opportunities to explore and share those teachings."),

            ("If you enjoy gaming as a hobby",
             "You do not need to develop games to share Christianity within gaming communities. Your personal profile, community participation, and creative activities can provide opportunities to express your faith.<br><br>"
             "Use a Christian profile description, create a Christian-themed avatar, build a church in a sandbox game, or organize a voluntary Christian gaming group.<br><br>"
             "Consider hosting a gaming event with an optional prayer gathering or Bible discussion afterward. Create a community where people can enjoy games while exploring Christianity if they wish.<br><br>"
             "Treat other players with patience and respect. If someone asks why you follow Jesus, share your testimony. Avoid repeatedly posting religious messages in unrelated channels or disrupting other people's games."),

            ("If you enjoy fandoms or online communities",
             "You can participate in communities centered on fictional characters, animation, music, technology, or other interests while openly identifying as a Christian.<br><br>"
             "Create Christian-inspired fan art, share faith-related reflections on your personal profile, or establish a clearly identified space for Christians who share your interests.<br><br>"
             "You could discuss how themes of sacrifice, hope, forgiveness, or redemption in a fictional story remind you of biblical teachings. Explain the connection as your own interpretation rather than claiming the story necessarily has a Christian meaning.<br><br>"
             "Let people discover that Christians can have diverse interests, personalities, artistic styles, and backgrounds. Follow community rules and keep religious discussions in appropriate spaces."),

            ("If you enjoy collecting or restoring technology",
             "Use your interest in computers, electronics, and vintage technology to create distinctive Christian resources.<br><br>"
             "Build a retro-style Bible reader, create a Christian screensaver for an old computer, design Scripture-themed desktop backgrounds, or restore a device and donate it to someone who needs access to educational or Christian material.<br><br>"
             "You could create a vintage-computing-inspired Gospel website, a digital Bible for older hardware, or a Christian demonstration program for a classic operating system.<br><br>"
             "Your hobby may reach people who would not ordinarily encounter traditional Christian media."),

            ("If you enjoy learning languages",
             "Use your language skills to help make Christianity accessible across cultural and linguistic boundaries.<br><br>"
             "Translate Christian educational material where you have permission, create multilingual Gospel explanations, or help a church communicate with visitors who speak another language.<br><br>"
             "You could create a collection of Christian phrases in different languages, develop a multilingual Bible study website, or help produce subtitles for Christian videos.<br><br>"
             "When translating Scripture or theological material, prioritize accuracy and consult established translations or knowledgeable reviewers rather than relying on unverified literal translations."),

            ("If you are a teacher, tutor, or educator",
             "Education can serve God by helping people develop knowledge, confidence, wisdom, and understanding. You can also use your teaching abilities to create resources that introduce interested learners to Christianity.<br><br>"
             "Develop Sunday school material, teach voluntary Bible study classes, create Christian educational videos, or write accessible explanations of Scripture.<br><br>"
             "If you teach a general subject, demonstrate patience, honesty, fairness, and genuine concern for your students.<br><br>"
             "Keep religious participation voluntary and respect the responsibilities of your educational role. In public schools and other settings where religious expression is restricted, do not use your authority to require students to participate in Christianity. Use appropriate independent or voluntary settings for evangelism."),

            ("If you work in healthcare or caregiving",
             "Reflect Christ's compassion through attentive, respectful care for people who are sick, frightened, lonely, or vulnerable.<br><br>"
             "Outside your professional responsibilities, you might volunteer with a Christian care ministry, create encouraging Scripture cards, or support a church's outreach to people experiencing illness.<br><br>"
             "When someone independently expresses interest in prayer or Christian spiritual support, respond within your professional responsibilities and their wishes. You may help connect them with an appropriate chaplain or spiritual care provider.<br><br>"
             "Never make care depend on religious participation or use someone's vulnerability to pressure them into conversion. Let your commitment to Jesus strengthen your compassion for every person you serve."),

            ("If you work in retail or customer service",
             "An ordinary customer-facing job can provide opportunities to demonstrate the patience, kindness, and honesty taught by Jesus.<br><br>"
             "Where workplace rules permit, you may express your faith through a Christian accessory or respectfully answer a question about your beliefs.<br><br>"
             "Outside work, use your experience communicating with people to help welcome visitors at church, distribute Christian resources at authorized events, or participate in voluntary outreach.<br><br>"
             "Do not underestimate the significance of treating someone with dignity during a difficult day. If an appropriate conversation about your faith arises, explain that your desire to care for others comes from following Christ."),

            ("If you are a mechanic, technician, or tradesperson",
             "Practical skills can become powerful instruments of Christian service. Repair something for a person who cannot afford assistance, volunteer to maintain church facilities, or help a Christian charity with equipment and infrastructure.<br><br>"
             "If you operate your own business, you may include an honest Christian statement on your website, display a Scripture verse in your workspace, or dedicate your work to God.<br><br>"
             "Create instructional content that helps others learn your trade, and explain your Christian motivation in your personal biography or an appropriate dedication.<br><br>"
             "Work honestly, charge fairly, and serve people regardless of their beliefs. Let your actions support the Gospel you proclaim."),

            ("If you are a scientist or researcher",
             "Use your curiosity and commitment to understanding the world as an opportunity to reflect on God's creation and the relationship between faith and knowledge.<br><br>"
             "Write personal reflections about Christianity and science, participate in voluntary discussions about faith, or create educational material exploring how Christians approach scientific questions.<br><br>"
             "Maintain rigorous research standards. Do not alter evidence, misrepresent findings, or present a theological conviction as an experimentally established conclusion.<br><br>"
             "Your commitment to truth, intellectual humility, and careful investigation can accompany an open Christian identity."),

            ("If you are a business owner or entrepreneur",
             "Dedicate your business to God and consider how its products, services, and public identity can communicate your Christian faith.<br><br>"
             "You might include a Christian statement on your website, create an explicitly Christian product line, donate to Gospel-centered ministries, or support organizations that distribute Scripture and provide practical assistance.<br><br>"
             "If you sell products directly, you could include a clearly identified optional Christian resource, an encouraging Scripture card, or a message explaining your faith.<br><br>"
             "Treat employees and customers fairly regardless of their religion. Keep hiring, compensation, advancement, and access to services separate from religious participation. A Christian business should demonstrate the love and integrity it publicly professes."),

            ("If you work in an office or administrative role",
             "Even routine administrative work can honor God. Approach your responsibilities with honesty, patience, diligence, and care for the people who depend on you.<br><br>"
             "Use your organizational skills to support a church, coordinate Christian events, maintain ministry records, or help manage a charitable outreach program.<br><br>"
             "Where appropriate and permitted, keep a personal Scripture reminder at your desk or participate in a voluntary workplace Christian fellowship group.<br><br>"
             "Your work may seem ordinary, but the abilities you develop can help Christian communities operate effectively and reach more people with the Gospel."),

            ("If you are a student",
             "You do not need to wait until adulthood or until you have a profession to serve Jesus. Your schoolwork, personal projects, interests, and friendships can provide opportunities to express your faith.<br><br>"
             "Create Christian artwork, write about faith when an assignment permits personal religious expression, participate in a voluntary Christian student group, or develop a personal project that introduces others to Scripture.<br><br>"
             "Wear Christian accessories where permitted, keep a Bible or devotional resource for personal use, or share your beliefs when a friend expresses interest.<br><br>"
             "Respect school rules, the purpose of assignments, and the freedom of other students. You can follow Jesus openly without expecting everyone around you to share your beliefs."),

            ("If you do not have a job or formal profession",
             "Your ability to serve God does not depend on employment, income, qualifications, or professional recognition. Your hobbies, relationships, creativity, and available time can all become opportunities for evangelism.<br><br>"
             "Write encouraging Christian messages, create free Gospel resources, volunteer at church, pray for others, share your testimony, or help someone begin reading the Bible.<br><br>"
             "If your circumstances limit what you can do, choose something manageable. A short Christian message, a small drawing, or a sincere conversation can still introduce someone to Jesus.<br><br>"
             "God's love for you is not measured by your productivity or the size of your ministry."),

            ("Make your personal identity reflect your faith",
             "You can express Christianity through the way you introduce yourself online and in appropriate public settings.<br><br>"
             "Include a statement in your personal biography such as <em>Christian artist creating for the glory of God</em>, <em>Developer and follower of Jesus Christ</em>, or <em>Saved by grace through faith in Jesus.</em><br><br>"
             "Use Christian symbols, Scripture references, or a link to a Gospel resource on your personal profile, website, portfolio, or creator page.<br><br>"
             "Your Christian identity can exist alongside your other interests and characteristics. You do not need to present yourself exclusively as a religious creator to identify openly as a follower of Christ."),

            ("Include Christian dedications in your personal projects",
             "A dedication is a simple way to acknowledge God and explain your faith without changing the primary purpose of a project.<br><br>"
             "<strong>Short dedication:</strong> <em>Created for the glory of God.</em><br><br>"
             "<strong>Personal dedication:</strong> <em>I dedicate this work to Jesus Christ, my Lord and Savior, with gratitude for His love and mercy.</em><br><br>"
             "<strong>Evangelistic dedication:</strong> <em>This work is dedicated to Jesus Christ, who died for our sins and rose again. Through Him, we can receive forgiveness and new life. If you would like to learn more, consider reading the Gospel of John.</em><br><br>"
             "Place a dedication in your credits, README, About page, artist statement, book introduction, album notes, or another suitable location in a project you control."),

            ("Use Scripture in meaningful ways",
             "Include relevant Bible passages in your personal work where they support the message or express your Christian inspiration.<br><br>"
             "Use John 3:16 when communicating God's love and salvation, Matthew 5:16 when discussing Christian witness, Ephesians 2:8 when explaining grace, or Colossians 3:23 when dedicating your work to God.<br><br>"
             "A verse can appear in a design, project description, wallpaper, song, personal website, or printed resource. Include its reference so someone can find the passage and read its surrounding context.<br><br>"
             "Avoid using Scripture merely as decoration when doing so would distort its meaning. Consider what the passage actually teaches and how your work communicates that teaching."),

            ("Create a permanent Gospel resource",
             "Instead of explaining Christianity from the beginning in every project, consider creating a dedicated resource that you can link to from your personal work.<br><br>"
             "Your resource could explain who Jesus is, why Christians believe He died and rose again, what salvation means, how to begin praying, and where to start reading the Bible.<br><br>"
             "Give it a clear title such as <em>Discover Jesus Christ</em>, <em>What Is the Gospel?</em>, or <em>Learn About Christianity.</em><br><br>"
             "Link to it from your personal website, creative portfolio, software documentation, social media biography, or Christian artwork. This gives interested people a consistent place to explore the faith at their own pace."),

            ("Use QR codes and physical resources",
             "Create clearly labeled QR codes that lead to Scripture, a Gospel explanation, a Christian website, or a resource introducing people to Jesus.<br><br>"
             "Include them on your own stickers, posters, business cards, artwork, bookmarks, or Christian merchandise. A label such as <em>Learn about Jesus</em> or <em>Discover the Gospel</em> helps people understand what they will open.<br><br>"
             "You could also create small printed cards containing John 3:16, a short Gospel explanation, and a link to further reading.<br><br>"
             "Distribute physical resources where you have permission and where people can freely choose whether to receive them. Do not disguise a religious destination as an unrelated service or resource."),

            ("Use symbolism alongside direct messages",
             "Christian symbols can express your faith and invite questions. The cross, empty tomb, ichthys, Alpha and Omega, and other Christian imagery can be incorporated into artwork, clothing, personal branding, and creative projects.<br><br>"
             "You might develop a personal design that incorporates a cross into your logo, create an illustration centered on the empty tomb, or use the ichthys as a small element in your personal artwork.<br><br>"
             "Symbolism can be meaningful, but not everyone will understand its significance. Where appropriate, accompany it with a Scripture reference, a Christian message, or an explanation of its connection to Jesus Christ."),

            ("Create explicitly evangelistic projects",
             "Not every project needs to be Christian, but consider regularly creating something whose primary purpose is to spread the Gospel.<br><br>"
             "An artist could create a Gospel illustration series. A developer could build an introduction-to-Christianity application. A musician could release an explicitly Christian song. A writer could publish a short guide explaining salvation.<br><br>"
             "Ask yourself whether someone encountering the project for the first time would understand who Jesus is, why His death and resurrection matter, and how they can learn more.<br><br>"
             "Do not be afraid to create work that openly proclaims Jesus Christ. Give it an honest description so people know what they are choosing to engage with."),

            ("Make Christianity accessible to unfamiliar audiences",
             "Remember that some people have never read the Bible, attended church, or heard a clear explanation of the Gospel. Others may have encountered Christianity primarily through stereotypes or harmful experiences.<br><br>"
             "Explain unfamiliar terms such as grace, repentance, salvation, and resurrection in plain language. Avoid assuming that everyone understands Christian vocabulary.<br><br>"
             "Create resources that welcome sincere questions and acknowledge that people may need time to explore what they believe.<br><br>"
             "Provide practical starting points, such as reading the Gospel of John, trying a sincere prayer, or speaking with a trustworthy Christian."),

            ("Create resources for people with disabilities",
             "Use your abilities to remove barriers that prevent people from accessing Scripture and Christian resources.<br><br>"
             "Create accessible Bible websites, large-print devotional material, audio Scripture recordings, captioned Christian videos, screen-reader-friendly applications, or simplified explanations for people who benefit from them.<br><br>"
             "If you design software, consider keyboard navigation, readable contrast, adjustable text sizes, and compatibility with assistive technology.<br><br>"
             "Making the Gospel accessible is a meaningful form of Christian service. People should not be excluded from exploring Jesus because a resource was designed without considering their needs."),

            ("Collaborate with other Christians",
             "You do not need to create every Christian resource alone. Find other believers who share your interests and consider working together.<br><br>"
             "An artist can illustrate a writer's devotional. A programmer can build a website for a musician's Christian project. A designer can help a church communicate more clearly. A translator can help make an existing resource available to new audiences.<br><br>"
             "Consider forming a Christian creative collective, open-source development group, art community, music collaboration, or other voluntary project dedicated to sharing Jesus.<br><br>"
             "Encourage one another, share knowledge generously, and remember that the purpose is to glorify God rather than compete for recognition."),

            ("When your work cannot contain explicit Christian messages",
             "Some employers, clients, institutions, and projects have legitimate boundaries concerning personal religious expression. You may also have circumstances in which openly expressing your faith would create a serious personal risk.<br><br>"
             "Respect the responsibilities of your role and consider opportunities outside those restrictions. Create independent Christian projects, maintain a personal faith page, volunteer your abilities, pray privately, or participate in Christian communities where you can express yourself freely.<br><br>"
             "You can still dedicate your work to God through prayer, honesty, diligence, and service. When a suitable opportunity arises, communicate your faith openly and sincerely.<br><br>"
             "Do not assume that one restricted environment means God cannot use your abilities elsewhere."),

            ("When you feel that your interests are incompatible with Christianity",
             "You may enjoy a particular aesthetic, musical genre, fictional universe, technology, or hobby that does not appear religious. This does not automatically mean that your interests cannot be used to glorify God.<br><br>"
             "Consider the actual content of what you create, how it affects others, and whether it conflicts with your Christian convictions. Bring those questions to God in prayer and reflect on Scripture.<br><br>"
             "Rather than abandoning an entire creative medium because it is not traditionally associated with Christianity, consider how you could use that medium to communicate the Gospel.<br><br>"
             "An unconventional Christian project may introduce Jesus to an audience that rarely encounters traditional religious material."),

            ("When you are afraid to express your faith",
             "You may worry that people will judge you, misunderstand your intentions, criticize your work, or reject you because you are Christian. Bring those fears to God honestly.<br><br>"
             "Begin with an expression of faith that you feel able to make. Add a Scripture reference to a personal project, create a Christian drawing, write a private testimony, or share a Gospel resource in an appropriate community.<br><br>"
             "As you grow more comfortable, consider more direct forms of evangelism. You can explain why you follow Jesus, create explicitly Christian content, or invite interested people to explore Scripture with you.<br><br>"
             "Courage does not require ignoring genuine safety concerns. Ask God for wisdom about when to speak, how to speak, and which opportunities are appropriate."),

            ("When someone asks why you include Christianity",
             "Explain your intentions sincerely rather than becoming defensive. A question about a Christian symbol, dedication, or message may become an opportunity to share the Gospel.<br><br>"
             "<strong>For a creative project:</strong> <em>My faith in Jesus is important to me, and I wanted to express that through something I enjoy creating.</em><br><br>"
             "<strong>For a technical project:</strong> <em>Programming is one of the abilities God has given me, and I wanted to use it to help people learn about Jesus.</em><br><br>"
             "<strong>For a Gospel message:</strong> <em>I believe Jesus died for our sins and rose again, and that through Him we can receive forgiveness and new life. I wanted to share that hope with anyone who is interested.</em><br><br>"
             "Give the person room to respond, ask questions, or decline further discussion."),

            ("When someone criticizes your Christian expression",
             "People may disagree with Christianity, dislike religious artwork, or question your decision to express faith through a project. Respond with patience and distinguish disagreement from personal mistreatment.<br><br>"
             "You might say, <em>I understand that you may not share my beliefs. This is a personal expression of my Christian faith, and you are free to disagree.</em><br><br>"
             "If someone identifies a genuine problem, such as an inaccurate Scripture quotation, an inappropriate placement, or a violation of an agreed project requirement, consider their concern carefully and correct what needs correcting.<br><br>"
             "You do not need to respond to every hostile comment. Continue creating faithfully without returning insults or treating criticism as permission to mistreat others."),

            ("Share the Gospel without coercion",
             "Be clear about your Christian beliefs and willing to proclaim Jesus, while respecting the freedom of others to accept or reject your message.<br><br>"
             "Do not make employment, education, healthcare, essential assistance, or access to an unrelated service depend on religious participation. Do not repeatedly approach someone who has asked you to stop.<br><br>"
             "Christian content can be direct, confident, and unapologetic without being deceptive or coercive. Clearly identify religious projects and allow people to decide whether they want to engage with them.<br><br>"
             "Remember that evangelism is an invitation to encounter Jesus Christ, not an attempt to control another person's conscience."),

            ("Give people a practical next step",
             "Whenever you create an explicitly evangelistic resource, consider what someone can do after encountering it.<br><br>"
             "Invite them to read the Gospel of John, learn about the death and resurrection of Jesus, explore a trustworthy Christian resource, pray sincerely, or visit a welcoming church.<br><br>"
             "You could include a message such as <em>Interested in learning about Jesus? Begin by reading the Gospel of John and asking God to help you understand what you read.</em><br><br>"
             "A clear next step can turn a brief encounter with Christian artwork, software, music, or writing into an opportunity for someone to explore the faith more deeply."),

            ("Give God the glory rather than seeking recognition",
             "Christian creativity and evangelism should ultimately point toward Jesus rather than toward the person creating the work.<br><br>"
             "You can take satisfaction in developing your abilities and producing excellent work while remembering to thank God for the opportunities and resources available to you.<br><br>"
             "Do not measure your spiritual worth by followers, downloads, sales, views, or the number of people who respond to your message.<br><br>"
             "Create faithfully, communicate the Gospel sincerely, and remember that the purpose is to glorify God rather than establish your own importance."),

            ("Do not underestimate the smallest expression of faith",
             "A Bible verse in a README, a Christian sticker on a laptop, a song about grace, a short Gospel explanation, or a single drawing about Jesus may seem insignificant.<br><br>"
             "However, you cannot always know who will encounter your work or what questions it may encourage them to ask. Someone might discover your Christian resource while searching for something entirely unrelated.<br><br>"
             "Paul describes planting and watering while God gives the increase. Your responsibility is to share faithfully, not to guarantee another person's response.<br><br>"
             "<strong>Do not wait until you have a large audience, professional qualifications, or a perfect idea before beginning to use your abilities for God.</strong>"),

            ("Make evangelism a continuing creative practice",
             "Consider making Christian expression a regular part of your creative life rather than something you attempt only once.<br><br>"
             "Set aside time to create a Christian project, write a devotional, design a Scripture graphic, improve a Gospel resource, or volunteer your abilities.<br><br>"
             "You might publish a Christian artwork each month, maintain an open-source Bible application, compose occasional worship music, or dedicate a recurring part of your personal blog to Christianity.<br><br>"
             "Choose a practice that fits your circumstances. Continue developing your abilities, learning Scripture, praying, and looking for new ways to introduce people to Jesus."),

            ("Begin with one concrete project",
             "Choose an interest or ability you already have. Ask yourself how you could use it to communicate the Gospel directly or help someone explore Christianity.<br><br>"
             "If you draw, create an illustration about Jesus. If you program, build a Scripture tool. If you write, explain the Gospel in your own words. If you compose music, write a song about salvation. If you design, create a Christian poster.<br><br>"
             "Give the project a clear Christian purpose, complete a manageable first version, and share it in an appropriate place where interested people can discover it.<br><br>"
             "Pray over your work, learn from the experience, and continue looking for opportunities to serve God through what you create."),

            ("Example prayer before beginning your work",
             "Heavenly Father, thank You for the abilities, interests, and opportunities You have given me. I dedicate my work and creativity to You. Please guide my thoughts, decisions, and actions so that what I create may glorify Your name.<br><br>"
             "Lord Jesus, help me communicate Your love, mercy, and saving grace. Give me courage to proclaim the Gospel, wisdom to recognize opportunities, and humility to treat others with kindness and respect.<br><br>"
             "Holy Spirit, guide me as I create. Help me recognize possibilities that I have overlooked and use my abilities faithfully. May the work of my hands encourage others to seek You and discover the hope found in Jesus Christ.<br><br>"
             "Let my work serve Your purposes rather than my pride. Help me remain faithful even when I cannot see the results. Thank You for allowing me to serve You through the things I love.<br><br>"
             "In Jesus' name, Amen."),

            ("Remember that your entire life can glorify God",
             "Christianity is not limited to Sunday worship, religious occupations, or explicitly Christian activities. Following Jesus can shape your creativity, relationships, responsibilities, interests, and everyday decisions.<br><br>"
             "Whether you are creating something beautiful, solving a technical problem, helping someone in need, or working on a small personal project, consider how your life can point toward Christ.<br><br>"
             "Proclaim the Gospel when appropriate, demonstrate the love of Jesus through your actions, and remain faithful even when your opportunities seem small.<br><br>"
             "<strong>Whatever you do, do it for the glory of God. Your talents can serve His kingdom, your creativity can communicate His truth, and your work can introduce someone to Jesus Christ.</strong>"),

        ), ("cl:3:23", "cl:3:17", "1co:10:31", "mt:5:14", "mt:5:16",
            "mt:28:19", "mc:16:15", "rm:1:16", "rm:10:14", "1pe:4:10",
            "1pe:3:15", "1co:3:6", "1co:15:3", "1co:15:4", "ef:2:8",
            "ef:2:10", "gl:6:9", "2tm:4:2", "cl:4:5", "cl:4:6",
            "jo:3:16", "jo:14:6", "rm:12:1", "rm:12:6", "sl:90:17")),
        ("evangelism-phrases", "Short messages to write or post", "Direct lines for a note, a caption, or a design.", (
            ("Point to Jesus", (
                "Jesus is King.",
                "Jesus loves you.",
                "Jesus is alive.",
                "Jesus conquered death.",
                "Jesus came to save.",
                "Jesus is worthy of praise.",
                "Jesus saves.",
                "Jesus Christ is Lord.",
                "Jesus is my Lord and my Savior.",
                "Jesus over everything.",
                "Know Jesus.",
                "There is power in the name of Jesus.",
            )),
            ("Encourage someone", (
                "Trust in the Lord.",
                "Bring your worries to God.",
                "There is hope in Jesus.",
                "God is near when your heart is broken.",
                "Let Jesus meet you in the middle of your grief.",
                "Your tears matter to God.",
                "You are so loved.",
                "God is not done with you.",
                "Run to Jesus. He’ll never let you go.",
                "Your worries matter to God.",
            )),
            ("Speak about grace", (
                "God’s grace is a gift.",
                "Come to Jesus with your burdens.",
                "God welcomes those who turn back to him.",
                "You can come to God as you are.",
                "God’s mercy is greater than your mistakes.",
                "Jesus offers forgiveness and a new beginning.",
                "Saved by grace.",
                "Jesus paid it all.",
                "He restores my soul.",
            )),
            ("Trust God in the waiting", (
                "Keep praying while you wait.",
                "You can trust God with what you cannot see.",
                "God is still present in the silence.",
                "Bring your unanswered questions to God.",
                "Take the next step with God.",
                "God’s faithfulness does not depend on how you feel today.",
                "God’s got this.",
                "In your waiting, God is working.",
                "Pray. Wait. Trust. Obey.",
                "Trust in the Lord’s plan.",
                "Walk by faith, not by sight.",
            )),
            ("Make room for prayer", (
                "Talk to God today.",
                "Pray before you rush.",
                "Bring God the words you don’t know how to say.",
                "Thank God for one thing today.",
                "Pray for someone by name.",
                "Ask God for wisdom before you decide.",
                "Pray about everything.",
                "God hears you.",
                "Take heart. The Lord listens.",
                "Spend more time with God.",
                "Dear Jesus, I need you.",
                "Keep praying.",
            )),
            ("Practice love", (
                "Love your neighbor in a way they can feel.",
                "Be kind when nobody is watching.",
                "Make room at your table.",
                "Listen before you answer.",
                "Forgive as someone who has been forgiven.",
                "Carry someone’s burden today.",
                "Love like Jesus.",
                "Love one another.",
                "Do everything in love.",
                "If you love someone, pray for them.",
                "Let your heart be the prettiest thing about you.",
            )),
            ("Choose courage and faithfulness", (
                "Follow Jesus in the small things.",
                "Do what is right even when it costs you.",
                "Ask God for courage to tell the truth.",
                "Keep doing good when no one applauds.",
                "Let your yes mean yes.",
                "Put God first today.",
                "Faith over fear.",
                "Follow Jesus.",
                "Stand in faith.",
                "Pursue Jesus.",
                "Jesus died for me, so I will live for him.",
            )),
            ("Give thanks and worship", (
                "Praise God in the ordinary moments.",
                "Let gratitude shape your day.",
                "Give God the credit.",
                "Thank God for daily bread.",
                "Worship God with how you live.",
                "Remember what God has done.",
                "God is good all the time.",
                "God is great.",
                "Thank you, Jesus.",
                "Lord, thank you for everything.",
                "Let joy fill you.",
                "Magnify Jesus.",
            )),
            ("Remember who you belong to", (
                "I’m a child of God.",
                "Loved by Jesus.",
                "God made you. You matter.",
                "I love Jesus.",
                "Jesus is my best friend.",
                "Living proof of a loving God.",
            )),
            ("Share the good news", (
                "Spread the Gospel.",
                "God is love.",
                "Only Jesus can truly satisfy.",
                "Jesus did it.",
            )),
        ), ("jo:3:16", "1co:15:4", "pv:3:5", "sl:34:18", "ef:2:8", "mt:11:28",
            "sl:27:14", "1ts:5:17", "tg:1:5", "gl:6:2", "gl:6:9", "rm:12:1", "jo:13:34", "2co:5:7", "rm:8:28", "1jo:4:8")),
        ("faith-conversations", "Faith conversation starters", "Natural ways to bring up Jesus and invite a response.", (
            ("Ask if they’re interested", (
                "“Would you like to read about Jesus together?”",
                "“Would you be open to hearing why I follow Jesus?”",
            )),
            ("Share something personal", (
                "“Prayer has helped me through a hard time. Would you like to hear a little about that?”",
            ), "Share a real example briefly, then give them room to respond."),
            ("Invite a next step", (
                "“Would you like to come to church with me sometime?”",
                "“Would you like to grab coffee and read a short passage together?”",
            )),
            ("Respect their answer", (
                "“No pressure. I’m happy to talk if you ever want to.”",
            ), "You can stay interested in the person even if they’d rather talk about something else."),
        ), ("jo:1:39", "1pe:3:15", "cl:4:5", "tg:1:19")),
    )),
    ("Exploring Christianity from different backgrounds", (
        ("exploring-christianity", "What to expect when exploring Christianity", "A starting guide for visiting a church, reading a Gospel, and asking questions.", (
            ("Start with Jesus", "Pick a Gospel and read a short passage at a time. Notice what Jesus says about God, what he does for people, and how the Gospel describes his death and resurrection. Write down one question you want to explore."),
            ("Visit at your own pace", "A service may include prayer, Bible readings, music, and a sermon. Ask an usher or church member what happens during Communion and whether visitors are invited to receive it. You can observe and ask questions afterward."),
            ("Ask about becoming a Christian", "If you decide to follow Jesus, ask how that church helps new believers learn, prepare for baptism, and find support. You can ask about the church’s beliefs and practices before choosing a congregation."),
            ("Make room for relationships", "A change in faith can bring relief, grief, excitement, or all three. You can take time to decide whom to tell. If a conversation feels unsafe, speak privately with someone you trust before sharing."),
        ), ("mc:1:14", "jo:20:30", "atos:2:38", "atos:2:42")),
        ("from-islam", "Coming from Islam", "Explore how Christians understand Jesus, the Trinity, and prayer.", (
            ("What may feel familiar", "If you are accustomed to regular prayer, fasting, or giving, you may recognize the importance Christians place on these practices, even where their rhythms differ. Jesus may already be familiar to you as a messenger honored in Islam."),
            ("What may be new", "Most Christian churches worship one God as Father, Son, and Holy Spirit and understand Jesus as divine. His death and resurrection are central to their faith. Ask someone to explain what Christians mean by the Trinity and why the cross matters."),
            ("A place to start", "Read the opening of John alongside the account of the resurrection. Compare what the Gospel claims about Jesus with what you have understood about him. Bring a question to a pastor or a Christian friend who will take your background seriously."),
        ), ("jo:1:1", "jo:20:26", "mt:28:19")),
        ("from-judaism", "Coming from Judaism", "Explore Jesus in his Jewish setting and think through questions of faith, family, and identity.", (
            ("What may feel familiar", "Jesus and his first followers were Jewish. Many of the stories, prayers, and texts you hear at church may already be familiar, though Christians often read them through the life of Jesus."),
            ("What may be new", "Christians confess Jesus as Messiah and understand his resurrection as central to that claim. You may hear different Christian views about how Torah and Jewish observance relate to following Jesus. Ask the congregation how it approaches these questions."),
            ("A place to start", "Read Luke’s account of Jesus reading in the synagogue. If you are concerned about holidays, family customs, or Jewish identity, name those questions directly. You deserve to be able to discuss them without hearing contempt for Jewish people or practice."),
        ), ("lc:4:16", "lc:24:25", "rm:11:17")),
        ("from-hinduism", "Coming from Hinduism", "Consider what changes when Jesus becomes the center of worship.", (
            ("What may feel familiar", "Hindu traditions differ widely. If devotional singing, family observances, or setting aside time for prayer are familiar to you, a church service may have some recognizable rhythms."),
            ("What may be new", "Christian worship centers on the one God and on Jesus as Lord. If rebirth has been part of your beliefs, compare that idea with the Christian hope of resurrection. Church traditions also differ in their use of images and other aids to prayer."),
            ("A place to start", "Read about Jesus raising Lazarus and ask how Christians understand resurrection. If you have questions about taking part in a family festival or ceremony, describe the specific practice to someone you trust. A family meal and a devotional act may call for different decisions."),
        ), ("jo:11:25", "1co:15:20", "rm:12:1")),
        ("from-buddhism", "Coming from Buddhism", "Explore Christian prayer, compassion, and hope in the resurrection.", (
            ("What may feel familiar", "Buddhist traditions vary, but if you have practiced meditation or cultivated compassion, you may recognize silence, self-examination, and concern for suffering in Christian life."),
            ("What may be new", "Christian prayer is directed to God and may include lament, confession, gratitude, or asking for help. The Christian story connects hope in the face of suffering to the death and resurrection of Jesus."),
            ("A place to start", "Try sitting quietly with a short Gospel passage. After reading, speak to God about a concern in your own words and choose one practical act of care. Ask a church leader how that congregation uses silence or meditation in prayer."),
        ), ("mt:6:6", "lc:10:30", "1co:15:20")),
        ("from-sikhism", "Coming from Sikhism", "Explore Christian beliefs about Jesus alongside familiar practices of devotion and service.", (
            ("What may feel familiar", "If singing hymns, serving neighbors, or sharing meals have been part of your life in a Sikh community, you may recognize those practices in Christian congregations too."),
            ("What may be new", "Christians honor Jesus as Lord and understand his death and resurrection as central to salvation. Most churches speak of the one God as Father, Son, and Holy Spirit. Ask how Christian ideas about grace and service fit together."),
            ("A place to start", "Read the account of Jesus washing his disciples’ feet and compare it with what service has meant to you. If you have questions about family expectations, dress, or visiting a church for the first time, ask someone who understands your community."),
        ), ("jo:13:12", "ef:2:8", "mt:28:19")),
        ("from-atheism", "Coming from atheism", "Explore Christian claims about God and Jesus at a pace that leaves room for questions.", (
            ("Start with your own questions", "People come to atheism for different reasons. You might have questions about evidence, suffering, the Bible, or experiences with churches. Start with the question that matters most to you and look for someone who will listen before they answer."),
            ("What may be new", "Christianity makes claims about God and about Jesus’ life, death, and resurrection. Read how two Gospel writers describe him and note what you find persuasive, confusing, or difficult. You can visit a church and observe while you are still deciding what you believe."),
            ("A place to start", "Read Luke’s introduction and John’s account of Thomas. If you want to try praying, you could say, “God, if you’re there, help me understand what’s true.” You can be honest about where you are."),
        ), ("lc:1:1", "jo:20:24", "1co:15:12")),
        ("from-nontheistic-satanism", "Coming from nontheistic Satanism", "Explore Christianity when Satan has been a symbol for you.", (
            ("What may feel familiar", "Nontheistic Satanist groups such as The Satanic Temple understand Satan symbolically. If compassion, freedom of conscience, or questioning authority drew you to that community, those concerns can be part of an honest conversation about Christianity."),
            ("What may be new", "Many churches understand Satan as a real spiritual adversary. Christians also speak about being accountable to God and learning to trust Jesus. Ask how a congregation handles disagreement, how its leaders are held accountable, and how it understands the difference between trust and coercion."),
            ("A place to start", "Read Jesus’ teaching about leadership and service in Mark. Consider what it would mean to follow someone who measures leadership by how people are served. If you visit a church, you can start by listening and ask your questions privately when you’re ready."),
        ), ("mc:10:42", "mt:4:1", "1ts:5:21")),
        ("from-theistic-satanism", "Coming from theistic Satanism", "Consider what following Jesus means if Satan has had a spiritual or devotional place in your life.", (
            ("Name what you’re coming from", "Theistic Satanism can mean different things to different people. If you speak to a pastor, describe your own beliefs or practices in your own terms. You can share as much as you’re comfortable sharing."),
            ("What may be new", "Following Jesus involves entrusting your life and worship to God. If that raises questions about rituals or commitments you once made, ask how the church understands repentance, grace, and baptism. Look for a conversation that lets you ask questions without fear or pressure."),
            ("A place to start", "Read Luke’s story of the returning son and Romans’ description of God’s love. If you choose to pray, you could begin with, “Jesus, help me understand your grace and show me how to follow you.” Ask a trusted church leader what their congregation offers to people exploring faith."),
        ), ("mt:4:10", "lc:15:20", "rm:8:38")),
    )),
    ("When people misuse faith", (
        ("lords-name", "When someone misuses the Lord’s name", "Treat God’s name with reverence and respond without embarrassing someone.", (
            ("Why it matters", "The command about God’s name calls Christians to take it seriously. That includes using it as a casual exclamation, swearing dishonestly in God’s name, or claiming God has endorsed a decision in order to pressure people."),
            ("Start with your own speech", "If an expression like “Oh my God” has become a habit, choose a different expression and give yourself time to change it. Keep your promises without bringing God in as a guarantee. When you give advice, distinguish your judgment from what you can actually show in Scripture."),
            ("Respond in proportion", (
                "For a casual remark: “I try to use God’s name with care. Would you mind using a different expression around me?”",
                "When someone claims God told them what you must do: “I’m going to take time to pray and seek advice before deciding.”",
                "If it’s a one-off remark from a stranger, you can let it pass. Save a firmer response for repeated disrespect or pressure.",
            )),
        ), ("ex:20:7", "mt:5:34", "tg:5:12", "2tm:2:24")),
        ("christian-nationalism", "When Christianity is tied to nationalism", "Talk about faith and politics without treating a country or party as God’s chosen side.", (
            ("Recognize the claim", "Christian nationalism ties national identity to Christianity and seeks a privileged place for Christianity in public life. You can love your country, vote from your convictions, and serve your neighbors while supporting the same civic rights for people of any faith or none."),
            ("Why Christians should resist it", "Jesus described his kingdom as distinct from earthly rule and taught his followers to lead by serving. Scripture pictures people from many nations worshiping together. When loyalty to a nation or party becomes a test of faith, it can make it easier to excuse mistreatment of neighbors or to dismiss fellow Christians."),
            ("Respond to the specific claim", (
                "“I’m glad we can care about our country. I don’t think anyone has to be Christian to belong here.”",
                "“Where do you see that in Jesus’ teaching? Can we read the passage in context together?”",
                "“Would we defend the same freedom of worship if our faith were in the minority?”",
            ), "Talk privately if that will help you listen to each other. If a discussion turns into contempt for a group of people, name that concern and step away if it continues."),
        ), ("jo:18:36", "mc:10:42", "ap:7:9", "rm:12:18")),
        ("christian-nationalism-us", "How Americans view Christian nationalism",
         "Understand the U.S. debate, examine your own choices, and respond to people around you.", (
            ("What the term means in the U.S.",
             "In U.S. debates, Christian nationalism usually refers to the belief that Christianity should define American identity and receive special standing in public institutions. A Christian can love the United States, vote from religious convictions, or talk about Jesus in public without believing the government should privilege Christianity.",
             None, (("Freedom Forum · What is Christian nationalism?", "https://www.freedomforum.org/what-is-christian-nationalism/"),)),
            ("What national polling found",
             "PRRI’s 2025 American Values Atlas classified 37% of U.S. adults as skeptics of Christian nationalism and 27% as rejecters, compared with 11% classified as adherents and 21% as sympathizers. Those categories come from answers to five questions about faith and government. They don’t tell us what image comes to mind when Americans hear the term.",
             None, (("PRRI · 2025 American Values Atlas", "https://prri.org/research/mapping-christian-nationalism-across-the-50-states-insights-from-prris-2025-american-values-atlas/"),)),
            ("Why people associate it with Republicans and MAGA",
             "PRRI found that support for Christian nationalist beliefs was associated with favorable views of Donald Trump across the states and with greater Republican representation in state legislatures. That overlap helps explain the association with MAGA politics. A party affiliation or vote alone tells you little about whether someone wants a government that privileges Christianity.",
             None, (("PRRI · Political associations", "https://prri.org/research/mapping-christian-nationalism-across-the-50-states-insights-from-prris-2025-american-values-atlas/"),)),
            ("Why LGBTQ+ rights come up",
             "In PRRI’s 2025 survey, 40% of people classified as Christian nationalism adherents agreed that transgender people deserve the same rights and protections as other Americans, compared with 92% of rejecters. The survey measures views on specific policies and rights. Speak about the policy and its effects without assuming you know the views of every Christian or Republican.",
             None, (("PRRI · LGBTQ+ rights in the 2025 American Values Atlas", "https://prri.org/research/mapping-support-for-lgbtq-rights-across-the-50-states-insights-from-prris-2025-american-values-atlas/"),)),
            ("What blending church and state can look like at school",
             "In a U.S. public school, a student praying privately or sharing their beliefs when other personal expression is allowed is exercising their own religious freedom. A teacher requiring the class to recite a Christian prayer or affirm belief in Jesus as part of an assignment uses school authority to impose religion. U.S. Department of Education guidance protects students’ voluntary expression and says teachers may not require religious affirmations or prayer in class.",
             None, (("U.S. Department of Education · Public-school prayer and religious expression", "https://www.ed.gov/laws-and-policy/laws-preschool-grade-12-education/preschool-grade-12-policy-documents/guidance-on-constitutionally-protected-prayer-and-religious-expression-in-public-elementary-and-secondary-schools"),)),
            ("Why Christians should resist it",
             "Jesus taught his followers to serve, and he refused to have his kingdom defended by force. When a country or party becomes a test of faith, it gets easier to excuse wrongdoing by your own side and to treat neighbors of other faiths as less deserving of a voice. The Christian hope pictured in Revelation brings people of many nations together around Jesus."),
            ("How to avoid adopting it", (
                "Before calling a policy Christian, look at what it does to the people affected. Would you defend the same policy if a different religion held power?",
                "Read Scripture in context before using it to defend a party, a leader, or a national story. Let it challenge your own side as readily as it challenges someone else’s.",
                "Practice your faith openly and defend the same freedom for your Muslim, Jewish, atheist, and other neighbors. Keep worship and prayer voluntary when people depend on your authority.",
            )),
            ("When someone thinks Christianity means Christian nationalism", (
                "“I understand why you might connect them, especially if someone used Christianity to pressure you. I follow Jesus, and I want people of any faith or none to have the same freedom I do.”",
                "“What have you seen Christians do that gave you that impression?”",
            ), "Listen to their experience and acknowledge specific harm. You can explain your own faith without asking them to defend Christianity or trust you right away."),
            ("When someone pressures you to adopt it", (
                "“I can love my country and follow Jesus without treating a party, candidate, or flag as a test of faith.”",
                "“I’m willing to discuss the policy. I won’t call someone a bad Christian for voting differently.”",
            ), "If you’re being asked to join a pledge, campaign, or activity you disagree with, a clear no is enough. Step away if the pressure continues."),
            ("When talking with someone who holds those views", (
                "“When you say we should be a Christian nation, what would that mean for a public-school student who practices another religion?”",
                "“What freedom would you want for your family if you were in the religious minority?”",
                "“I’ll keep talking if we can discuss the issue without insulting the people affected.”",
            ), "Ask about a concrete proposal before debating labels. You can disagree firmly, name who would be affected, and end the conversation if it becomes demeaning."),
        ), ("jo:18:36", "mc:10:42", "ap:7:9", "mt:22:39", "rm:12:18")),
        ("sharing-faith-without-pressure", "Sharing your faith without pressuring others",
         "Practice your faith openly while respecting the freedom of people of other religions or no religion.", (
            ("Check whether they can freely decline",
             "Talking about Jesus, preaching, posting about faith, or wearing a Christian tattoo can express your beliefs. A conversation changes when the other person depends on you for grades, a job, housing, or essential help. If saying no could cost them something, take the invitation out of that situation."),
            ("Keep faith voluntary when you have authority", (
                "At school, treat students’ voluntary religious expression evenhandedly. Keep your role as a teacher or coach separate from any invitation to join you in worship.",
                "At work, keep hiring, shifts, and advancement separate from whether anyone comes to a Bible study or joins a prayer.",
                "When providing food, a ride, or other help, make the help available whether or not someone prays with you or listens to a message.",
            )),
            ("Respect another person’s faith", (
                "Ask “Would you like to talk about what we believe?” Accept a no the first time.",
                "If someone tells you what they practice, listen to their account before trying to explain their religion to them.",
                "If you invite someone to church, say what the event involves and make it easy to decline. Keep the friendship whether or not they come.",
            )),
            ("If you’ve already pushed too hard",
             "Try “I kept bringing up religion after you asked me to stop. I’m sorry. I’ll respect your answer.” Follow through. If you made help or access depend on joining in, remove that condition and tell the person clearly."),
        ), ("1pe:3:15", "cl:4:5", "mt:22:39", "lc:10:30")),
        ("anti-lgbtq-mistreatment", "When Christians mistreat LGBTQ+ people", "Respond to slurs, harassment, and exclusion with clear boundaries and support.", (
            ("Why it matters", "Christians and churches disagree about sexuality and gender. Those disagreements give no permission to mock, threaten, or shame anyone. Jesus teaches love of neighbor, and James warns against using the same mouth to praise God and curse people made in God’s likeness."),
            ("Name what happened", (
                "“Please don’t use that word here. It’s demeaning.”",
                "“We can discuss what we believe without making someone the subject of a joke.”",
                "“I’m ending this conversation if the insults continue.”",
            )),
            ("Support the person affected", "Ask privately what would help. Offer to sit with them, leave with them, or accompany them to speak to a trusted leader if they want that. Keep their private information private. If a threat makes the situation unsafe, prioritize getting away and seeking help."),
            ("Address a pattern", "If it keeps happening in a church or group, tell a trusted leader what was said or done and ask what will change. If leaders dismiss the harm or participate in it, it’s reasonable to step away and look for a community where people are treated with dignity."),
        ), ("mt:22:39", "tg:3:9", "ef:4:29", "rm:12:15")),
    )),
    ("Bible essentials", (
        ("christianity-myths", "Common myths about Christianity",
         "Check biblical misconceptions, historical claims, and stereotypes about Christians against their sources.", (
            ("“The forbidden fruit was an apple.”",
             "Genesis describes fruit from the tree of the knowledge of good and evil. It gives no species. An apple is a familiar image in later art and storytelling.", None,
             ("gn:2:16", "gn:3:6")),
            ("“The Bible says three kings visited Jesus.”",
             "Matthew calls the visitors Magi, rendered as wise men in the KJV. He lists three kinds of gifts, but gives neither the number of visitors nor royal titles.", None,
             ("mt:2:1", "mt:2:11")),
            ("“The Bible gives December 25 as Jesus’ birthday.”",
             "December 25 is a traditional date for celebrating Jesus’ birth. Matthew and Luke give no calendar date for it.", None,
             ("mt:1:18", "lc:2:1", ("Biblical Archaeology Society · How December 25 became Christmas",
              "https://www.biblicalarchaeology.org/daily/people-cultures-in-the-bible/jesus-historical-jesus/how-december-25-became-christmas/"))),
            ("“The Bible says money is the root of all evil.”",
             "Paul’s warning in 1 Timothy is about the love of money. The surrounding passage also tells people who have wealth to avoid arrogance and share generously.", None,
             ("1tm:6:9", "1tm:6:17")),
            ("“God helps those who help themselves is a Bible verse.”",
             "It’s a proverb from outside the Bible. Scripture values responsible action and also describes God’s help for people who are powerless. Paul gives that second emphasis in Romans 5.", None,
             ("rm:5:6", ("Billy Graham Evangelistic Association · Is the saying in the Bible?",
              "https://www.billygraham.ca/answer/all-my-life-ive-heard-the-expression-god-helps-those-who-help-themselves-and-i-think-our-society-would-be-a-lot-better-off-if-people-practiced-it-by-working-harder-where-is-it-found-in-the-bi/"))),
            ("“God won’t give you more than you can handle.”",
             "Paul’s promise in 1 Corinthians concerns temptation and a way to withstand it. When Paul describes suffering in 2 Corinthians, he says the trouble was beyond his ability to endure and drove him to rely on God. The two passages are about different situations.", None,
             ("1co:10:13", "2co:1:8")),
            ("“Jesus said you should never correct anyone.”",
             "In Matthew 7, Jesus warns against judging others while ignoring your own faults. His example ends with taking responsibility for your own fault first so you can see clearly enough to help. Paul likewise calls for gentleness when correcting someone.", None,
             ("mt:7:1", "mt:7:5", "gl:6:1")),
            ("“Good deeds buy your way into heaven.”",
             "Ephesians describes salvation as a gift of grace received through faith and describes good works as part of the life that follows. Christian traditions explain the relationship between faith and works differently. Read Ephesians and James together to see why the subject is more than a tally of good deeds.", None,
             ("ef:2:8", "tg:2:14")),
            ("“Real Christians never struggle with doubt.”",
             "Mark records a man asking Jesus for help even as he struggles to believe. John describes Thomas asking for evidence of the resurrection. Both stories leave room to bring questions into the open.", None,
             ("mc:9:24", "jo:20:24")),
            ("“Suffering proves God is punishing someone.”",
             "In John 9, Jesus rejects the disciples’ assumption that a man’s blindness was caused by his sin or his parents’ sin. Job’s story also challenges the assumption that hardship always tells you what a person deserves.", None,
             ("jo:9:1", "jó:42:7")),
            ("“Following Jesus guarantees an easy life.”",
             "Jesus tells his followers they will face trouble. Paul describes hardship in his own life, and Hebrews remembers faithful people who endured suffering. These passages offer hope in hardship without promising a life free of it.", None,
             ("jo:16:33", "2co:11:23", "hb:11:35")),
            ("“Constantine invented Christianity or chose the Bible at Nicaea.”",
             "Christian communities and writings already existed before Constantine. He convened the Council of Nicaea in 325, which dealt with questions about Christ’s relationship to the Father, among other issues. The council did not select the books of the Bible. The canon took shape over time.", None,
             ("1ts:1:1", ("The Gospel Coalition · The Council of Nicaea and the biblical canon",
              "https://www.thegospelcoalition.org/article/nicaea-canon/"))),
            ("“The King James Version is the original Bible.”",
             "The KJV is an English translation first published in 1611. The texts it translates were written centuries earlier in Hebrew, Aramaic, and Greek. Earlier English translations also existed.", None,
             (("University of Cambridge · Biblical texts, languages, and early translations",
               "https://www.corpus.cam.ac.uk/articles/making-bible-texts-and-languages"),)),
            ("“Every Christian Bible has exactly 66 books.”",
             "Many Protestant editions have 66 books. Catholic editions typically count 73, and Orthodox churches can differ in the books they include or how they count them. If you’re comparing two editions, check their contents pages and the traditions that produced them.", None,
             (("USCCB · Differences between Catholic and Protestant editions",
               "https://www.usccb.org/offices/new-american-bible/do-translations-matter"),
              ("Bible Gateway · Protestant, Catholic, and Orthodox Bibles",
               "https://www.biblegateway.com/learn/bible-101/choosing-a-bible/protestant-catholic-orthodox-bibles/"))),
            ("Stereotypes about Christians",
             "People can disagree with Christian beliefs, criticize a church, or name harm they experienced. A stereotype takes a claim about some people or institutions and applies it to every Christian. Ask whether the claim is about a specific teaching, decision, or person."),
            ("“In the U.S., being Christian means being Republican or MAGA.”",
             "Christians belong to different parties and draw different conclusions from their faith. In Pew’s 2024 analysis of registered voters, Black Protestant voters leaned heavily Democratic, while Catholic voters were divided between the two major parties. A person’s religion alone doesn’t tell you how they vote or whether they support Christian nationalism.", None,
             (("Pew Research Center · Party affiliation by religious group",
               "https://www.pewresearch.org/politics/2024/04/09/party-identification-among-religious-groups-and-religiously-unaffiliated-voters/"),)),
            ("“All Christians are hostile to LGBTQ+ people.”",
             "LGBTQ+ people have faced real hostility from Christians and Christian institutions. Christians also include LGBTQ+ people and people who support their rights. In PRRI’s 2025 U.S. survey, majorities of both white Christians and Christians of color supported laws protecting LGBTQ+ people from discrimination in jobs, housing, and public accommodations. That survey measures support for those laws, which can differ from a church’s teaching or how someone treats people in practice.", None,
             (("PRRI · Support for LGBTQ+ nondiscrimination protections",
               "https://prri.org/research/mapping-support-for-lgbtq-rights-across-the-50-states-insights-from-prris-2025-american-values-atlas/"),)),
            ("“Christians have to reject science.”",
             "Some Christians reject specific scientific findings, including evolution. Others accept the scientific evidence for evolution and understand Genesis in a way that is compatible with it. Ask what a person actually believes about a particular finding before assuming their position.", None,
             (("National Academies · Science, evolution, and religious belief",
               "https://www.nationalacademies.org/evolution-resources"),)),
            ("“Christianity is just a Western religion.”",
             "The earliest Christian communities formed in the eastern Mediterranean. Today Christianity has communities around the world. In Pew’s 2020 estimates, sub-Saharan Africa had the largest share of the world’s Christians, followed by Latin America and the Caribbean, then Europe.", None,
             ("atos:2:5", ("Pew Research Center · Regional distribution of Christians",
                          "https://www.pewresearch.org/religion/2025/06/09/christian-population-change/"))),
            ("“People are only Christian because they were raised that way or fear hell.”",
             "Upbringing and fear can play a role in some people’s stories. People also come to faith in adulthood, change their beliefs, or describe following Jesus out of trust, conviction, or gratitude. If you’re discussing why someone believes, ask them rather than assigning them a motive.", None,
             ("atos:16:13", "1jo:4:18")),
            ("“Every Christian invitation is an attempt to force conversion.”",
             "A person can offer to talk about Jesus and accept a no. Pressure begins when refusal brings a penalty, when a person keeps pushing after being asked to stop, or when help depends on participating. Christians are called to explain their hope with gentleness and respect.", None,
             ("1pe:3:15", "cl:4:5")),
            ("“When a church covers up abuse, every Christian is responsible.”",
             "People who abuse others or protect abusers should be held accountable, including when they act through a church. Take survivors’ accounts seriously and ask who had power, what they knew, what they did, and what needs to change. Blaming people solely for being Christian can obscure who actually had responsibility.", None,
             ("ef:5:11", "tg:3:1")),
            ("“It’s fair to mock or exclude someone simply because they’re Christian.”",
             "You can disagree with Christianity, criticize harmful conduct, or distance yourself from someone who mistreats you. Ridiculing someone’s identity or shutting them out solely for being Christian is prejudice. A Christian response can be firm without returning the insult.", None,
             ("rm:12:17", "1pe:3:9")),
        ), ("atos:17:11",)),
        ("ten-commandments", "The Ten Commandments", "An everyday guide to the commands in Exodus 20.", (
            ("Put God first", "Give God your first loyalty. Keep other commitments and loyalties in their proper place."),
            ("Do not make idols", "Worship God rather than treating an image, possession, or achievement as something worthy of worship."),
            ("Treat God’s name with reverence", "Speak about God honestly. Do not invoke God’s name to lend weight to a lie or to pressure someone."),
            ("Set apart time for rest and worship", "Make room to stop working and turn your attention to God. Extend that opportunity for rest to others."),
            ("Honor your father and mother", "Treat your parents with respect and care where you can. You can maintain safe boundaries when a relationship is harmful."),
            ("Do not murder", "Respect the value of human life. Take anger and harm seriously before they escalate."),
            ("Do not commit adultery", "Be faithful to your marriage commitments and respect other people’s commitments."),
            ("Do not steal", "Respect what belongs to others. Ask before taking or using things and return what you owe."),
            ("Do not bear false witness", "Speak truthfully about other people, especially when your words could harm them."),
            ("Do not covet", "Notice when wanting what someone else has turns into resentment. Practice gratitude and respond generously."),
        ), ("ex:20:1", "dt:5:6", "mt:22:37")),
        ("love-your-neighbor", "What loving your neighbor looks like", "Turn care for others into a regular practice.", (
            ("Notice what someone needs", "Pay attention to people you might ordinarily pass by. Ask what help would be welcome before assuming you know."),
            ("Offer help you can give", "Make a call, bring a meal, offer a ride, or help with an errand. Choose something concrete and keep your promise."),
            ("Include someone outside your circle", "Look for one way to show the same care to a person you disagree with or rarely notice."),
        ), ("mt:22:39", "lc:10:30", "1jo:3:18")),
    )),
)


BACKGROUND_SOURCES = {
    "christian-nationalism": ("Freedom Forum · What Is Christian Nationalism?",
                              "https://www.freedomforum.org/what-is-christian-nationalism/"),
    "from-atheism": ("Stanford Encyclopedia of Philosophy · Atheism and Agnosticism",
                     "https://plato.stanford.edu/entries/atheism-agnosticism/"),
    "from-nontheistic-satanism": ("The Satanic Temple · Frequently Asked Questions",
                                 "https://thesatanictemple.com/pages/faq"),
    "from-theistic-satanism": ("Oxford Academic · The Devil’s Party: Satanism in Modernity",
                              "https://academic.oup.com/book/11601"),
    "from-islam": ("Islamic beliefs", "https://pluralism.org/islamic-beliefs"),
    "from-judaism": ("God, Torah, and Israel", "https://pluralism.org/god-torah-and-israel"),
    "from-hinduism": ("Hinduism", "https://pluralism.org/hinduism-0"),
    "from-buddhism": ("Buddhism", "https://pluralism.org/buddhism-0"),
    "from-sikhism": ("The Word of God in Sikhism", "https://pluralism.org/the-word-of-god"),
}


def verse_link(reference, books):
    abbrev, chapter, verse = reference.split(":")
    index, book = books[abbrev]
    return (f"{book['name']} {chapter}:{verse}", f"#read/en_kjv/{index}/{chapter}/{verse}")


@lru_cache(maxsize=1)
def extra_sections():
    books = {book["abbrev"]: (index, book) for index, book in enumerate(kjv_books(), 1)}
    sections = []
    for title, guides in GUIDES:
        entries = []
        for slug, name, intro, steps, references in guides:
            links = [verse_link(reference, books) for reference in references]
            linked_steps = [
                (*step[:3], tuple(verse_link(source, books) if isinstance(source, str) else source
                                  for source in step[3]))
                if len(step) > 3 else step
                for step in steps
            ]
            entries.append(dict(
                slug=slug, title=name, intro=intro, steps=linked_steps, links=links,
                background=BACKGROUND_SOURCES.get(slug),
            ))
        sections.append((title, entries))
    return sections
