from functools import lru_cache

from profiles import kjv_books


# Each guide contains original practical advice and optional links for further reading.
GUIDES = (
    ("How-tos", (
        ("pray", "How to pray", "A simple way to begin talking with God.", (
            ("Start honestly", "Find a moment you can give your attention to God. Begin in your own words. You can bring gratitude, confusion, grief, or silence."),
            ("Make room for others", "Thank God for something specific, ask for what you need, and pray for someone else by name. If you have done wrong, name it and ask for forgiveness and help to change."),
            ("Take one step", "End by naming one way you can act on what you prayed about. Keep the practice small enough to return to tomorrow."),
        ), ("mt:6:6", "mt:6:9", "fp:4:6")),
        ("repent", "How to repent", "Turn back to God and take a concrete step toward change.", (
            ("Name what happened", "Tell God plainly what you did and what it cost someone else. Ask for forgiveness and for the willingness to act differently."),
            ("Make repair where you can", "If you caused harm, acknowledge it without asking the other person to comfort you. Return what you took, correct what you said, or make another appropriate repair. Respect their boundaries."),
            ("Plan for the next choice", "Identify one situation where you tend to repeat the behavior. Change what you can about that situation and ask a trusted person to help you follow through."),
        ), ("1jo:1:9", "lc:19:8", "pv:28:13")),
        ("worship", "How to worship", "Give God your attention in gathered worship and ordinary life.", (
            ("Begin with gratitude", "Name something about God's character you want to remember. Thank God in prayer, sing if you want to, or spend a few minutes reflecting on a passage."),
            ("Worship with others", "Join a church service if you can. Listen, pray with the congregation, and take part in ways that fit your church tradition."),
            ("Carry it into the day", "Choose one ordinary act of service and offer it to God. Treat someone with patience, help with a task, or set aside time to check on a neighbor."),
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
