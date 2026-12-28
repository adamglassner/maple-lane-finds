package main

// Page is one screen of story. Hand pages are written in Amos's, Ike's, June's or Clara's hand.
type Page struct {
	Who  string // heading, e.g. whose letter it is
	Text string
	Hand bool
	Pic  string // object picture: ev_<Pic>
}

const (
	modeNames = iota
	modeShapes
	modeRiddles
	modeScrambled
	modeLight // by lantern, in the dark
	modeMixed
	modeVowels // names with the vowels rubbed out
	modeClose  // a close-up of one small part
)

type Chapter struct {
	Title, Place, Where string
	Mode                int
	Goal, Key           string // hunt: what we're after, and the last thing it turns up
	Puzzle, PuzzleName  string
	Intro, Middle, End  []Page
	Journal             string // one-line summary for the scrapbook
}

var chapters = []Chapter{
	{Title: "The Last Pressing", Place: "mill", Where: "Pell's Cider Mill · October 24, 9:00 AM", Mode: modeNames, Goal: "Take stock of the cider mill", Key: "ledger", Puzzle: "sort", PuzzleName: "Sorting the Crates",
		Intro: []Page{
			{Text: "For a hundred years the best cider in Harlow County came from one apple. They called it the Maple Lane Gold. It was small and freckled and so sweet that the bees followed the wagons into town. There was only ever one tree, at the bottom of the old orchard, and in the fall of 1971 it died. Folks on the Lane still talked about that cider the way they talked about the summer of a good year."},
			{Text: "Nora Pell had heard the story all her life, mostly from her grandfather. Amos Pell had pressed the Gold for thirty years. He never pressed anything with the same love afterward, though he kept the mill going until the spring he died, at ninety-three, with a crate of Macouns half sorted at his feet."},
			{Text: "Nora drew maps for the highway department, three hundred miles away. She had come back to Maple Lane for one week. The papers were ready. On the first of November the mill and the farm would go to Danforth Orchards, and she would drive home with whatever fit in the car."},
			{Text: "The mill smelled exactly the way it always had, of apples and wet oak and the cold. Her grandfather's coat still hung by the press. It seemed wrong to take one thing down without first knowing what everything was. So she rolled up her sleeves and started looking."},
		},
		Middle: []Page{
			{Pic: "ledger", Text: "The ledger was on the shelf over the press, behind the jars of nails, where he'd kept it since before she was born. Every pressing for sixty years was in it, in his small square hand. Bushels, gallons, the weather, who came to help."},
			{Who: "The last entry in the ledger", Hand: true, Text: "October 30. The Gold crates are sorted for the press, the way I promised them. Nobody came. Same as every year. I'll sort them again next fall. A.P."},
			{Text: "\"The Gold crates,\" Nora said aloud. The tree had died fifty years ago. But there were four old crates stacked in the corner, stenciled PELL, with every kind of apple jumbled in together: Macouns and Cortlands and russets and some small freckled yellow ones she had never seen. Her grandfather had never once in his life put two kinds of apple in one crate. If he had promised someone they'd be sorted, then sorted they would be."},
		},
		End: []Page{
			{Text: "The last apple went into the last crate, and the crate settled with a little wooden knock. Underneath, where the boards had warped, a square of paper was nailed to the floor. A shipping label, very old. MAPLE LANE GOLD, it said, and a date: April 1972."},
			{Text: "April 1972. Six months after the tree was supposed to have died. And the yellow apples in the fourth crate were small and freckled, and when Nora bit into one, standing there in her coat, it was so sweet that she had to sit down on the floor."},
			{Who: "Folded inside the ledger's back cover", Hand: true, Text: "Ike has the record. June has the press. Clara has the way. I have the key. We said we would bring her out together, or not at all. A."},
			{Text: "Ike Delgado had taught at the schoolhouse for forty years. His son Ray still ran the farm stand out on the county road. Nora put three yellow apples in her coat pocket, locked the mill behind her, and went to ask what her grandfather had been keeping in a crate for fifty years."},
		},
		Journal: "The Gold apple didn't die in 1971. Amos sorted crates of it every year, for friends who never came."},

	{Title: "The Roadside Stand", Place: "farmstand", Where: "Delgado's Farm Stand · October 25, 10:30 AM", Mode: modeShapes, Goal: "Search the farm stand by outline", Key: "pocketknife", Puzzle: "plot", PuzzleName: "The Pumpkin Plot",
		Intro: []Page{
			{Text: "Ray Delgado was a big man in a feed-store cap, unloading pumpkins two at a time from the back of a truck. He knew who she was before she said a word. \"You've got Amos's walk,\" he said. \"Like you're measuring the road.\""},
			{Text: "She showed him the apples. He turned one over in his big hand for a long time. \"My dad used to say there was no such apple as the Gold,\" he said. \"Then he'd get this look. He and your granddad didn't speak for forty years, you know. I never did find out why. Dad would only say, 'Ask Amos.' And Amos would only say, 'Ask Ike.'\""},
			{Text: "The stand was a riot of fall, with gourds in bins and mums in pots and corn tied in shocks against every post. Ray was opening the pick-your-own patch for the fair on Saturday, and he was three days behind. \"Dad left a box of things for Amos's people,\" he said. \"I put it somewhere safe. Which means I put it somewhere.\""},
		},
		Middle: []Page{
			{Pic: "pocketknife", Text: "It was a grafting knife, with a curved blade and a horn handle worn smooth. Ike Delgado's initials were cut into the handle. Beside them, newer and less tidy, someone had added three more: A.P., J.A., C.W."},
			{Text: "\"That's a grafting knife,\" Ray said slowly. \"You use it to splice a cutting from one tree onto another. Dad had a dozen, but this was his good one. He gave it away the year I was born. I always wondered who to.\" There was a slip of paper wound around the blade. Desk four, it said. Nothing else."},
			{Text: "Before he could say more, a school bus pulled in, and thirty children ran for the patch, and Ray's face fell. The pumpkins were still in the truck. \"There's a way you plant them for picking,\" he said. \"Every vine gets its one pumpkin, right next to it. No two pumpkins touching, or they rot each other. Dad could lay out a patch in his head. I've always needed paper.\""},
		},
		End: []Page{
			{Text: "The last pumpkin went down beside the last vine, and the children poured in with their wagons. Ray stood beside Nora with his hands in his pockets and watched them go."},
			{Text: "\"Desk four,\" he said. \"That'd be the schoolhouse. It's a museum now. They kept all of Dad's things the way he left them.\" He looked at the knife in her hand. \"If he and your granddad were grafting something in secret, I'd like to know what. I'd like to know it was worth forty years of not talking.\""},
			{Text: "He gave her the key to the schoolhouse off his own ring. \"Go on,\" he said. \"I'll finish here. And Nora? Bring me one of those apples back, if it's what I think it is.\""},
		},
		Journal: "Ike Delgado's grafting knife bears four sets of initials: Ike, Amos, June and Clara."},

	{Title: "Desk Four", Place: "schoolhouse", Where: "The Maple Lane Schoolhouse · October 25, 2:00 PM", Mode: modeScrambled, Goal: "Unscramble the spelling bee list", Key: "slate", Puzzle: "seeds", PuzzleName: "The Seed Drawers",
		Intro: []Page{
			{Text: "The schoolhouse had one room, one stove and twenty-four desks bolted to the floor in rows. Someone still dusted it. The map of the world on the wall still had countries that weren't there anymore, and the clock above the blackboard had stopped at ten to three."},
			{Text: "Ike Delgado had taught here from 1958 to 1998. His picture hung by the door: a slight man in a cardigan, squinting into the sun, with an apple on his desk that a student must have brought him. Nora looked at the apple a long time. It was small and freckled."},
			{Text: "His last spelling bee list was still chalked on the board, but the museum's volunteers had wiped half of it trying to clean it, and the letters had gone back together any old way. All right, Nora thought. One more lesson."},
		},
		Middle: []Page{
			{Pic: "slate", Text: "Desk four had a slate in it, in a wooden frame. On one side a child had drawn a horse. On the other, in a teacher's careful hand that had been gone over in pencil to keep it from fading, there was a record."},
			{Who: "On the back of the slate", Hand: true, Text: "April 9, 1972. Four scions of the Gold, cut from the old tree before the county took it down. Grafted onto the wild crab in the Pell back field. Two took. If she bears, we bring her out together at the Harvest Fair. Seed drawer six. I.D."},
			{Text: "Seed drawer six was in the big cabinet at the back, which had thirty-six little drawers, each with a picture of a seed on its handle. They were all jumbled. Ike had used it to teach the children patience: each row, each column and each block of six had to hold one of every seed, and only then would the cabinet's catch let go. There was a faded card taped to the side. Some of the drawers had been left in place, to help."},
		},
		End: []Page{
			{Text: "The catch let go with a click, and drawer six slid open by itself. Inside, on a bed of old seed packets, was a letter in a plain envelope, addressed to June Abbott at the pie shop. It had never been sealed."},
			{Who: "The letter in drawer six", Hand: true, Text: "June, I took Amos's side and I shouldn't have. You were right that she belongs to the whole Lane. He was right that she isn't ready. We were both too proud to say it, and now he won't speak to me and you won't speak to him, and I'm a schoolteacher, so I've written a letter instead of saying anything. I'll bring it to you tomorrow. Ike"},
			{Text: "He never had. Nora sat at desk four with the letter in her lap, a grown woman at a child's desk. So that was it: they'd fought over the tree. One thought it should go to the town, and the other thought it wasn't ready. Fifty years of not speaking over a tree that was still alive."},
			{Text: "The pie shop was on the corner of Maple and Main. Nora had been eating June Abbott's pies since before she had teeth. She put the letter in her pocket with the apples, and on the way out she started the clock."},
		},
		Journal: "Ike's slate: in 1972 the four friends grafted the Gold onto a wild crab apple in the Pell back field. Then they fell out over it."},

	{Title: "A Cup of Cider", Place: "pieshop", Where: "Abbott's Pie Shop · October 26, 7:30 AM", Mode: modeVowels, Goal: "Fill in the smudged recipe list", Key: "recipe_tin", Puzzle: "pitchers", PuzzleName: "The Measuring Pitchers",
		Intro: []Page{
			{Text: "Tess Abbott had her grandmother's shop, her grandmother's rolling pin and her grandmother's way of looking at you over her glasses as though you'd tracked something in. It was the week before Halloween, the busiest week of her year, and the counter was lined three deep with pies."},
			{Text: "She read Ike's letter with flour on her fingers, and set it down very carefully on the one clean corner of the counter. \"Grandma said once that she'd had two best friends,\" she said, \"and she'd lost them both over an apple. I thought it was just one of her sayings.\" She laughed and wiped her eyes with her wrist. \"I guess not.\""},
			{Text: "\"She had a recipe for it,\" Tess said. \"For pressing it. She used to say the Gold was too sweet to press like any other apple, and only she knew how to bring it back down to earth. She kept it in her recipe tin with everything else. I can't read half that list anymore, and I've been baking off it for twenty years.\""},
		},
		Middle: []Page{
			{Pic: "recipe_tin", Text: "The recipe tin was dented and painted with apples, and it lived in the flour bin, where only a baker would think to look. It was packed with cards, every one of them spotted and smudged. The one at the very back was in a different hand. Older. Bossier."},
			{Who: "The card at the back", Hand: true, Text: "Maple Lane Gold, for pressing. Four cups of cider to the crock to start the mother. Not three. Not five. FOUR. Measure it true or don't bother. J.A."},
			{Text: "\"Four cups exactly,\" said Tess, and looked around the kitchen in dismay. The measuring cups had gone out with the fair order. All she had were Grandma's old stoneware pitchers. Nobody had marked a line on any of them, ever, and June had refused to have a measuring jug in the house. \"She'd say any fool can measure with a cup,\" said Tess. \"She did it with pitchers, pouring back and forth, and she never once spilled.\""},
		},
		End: []Page{
			{Text: "The fourth cup went into the crock exactly to the brim of the pitcher, and Tess let out her breath. Behind the cards in the tin there was one more thing. It had slipped down flat against the bottom: a folded note on pie-shop paper, unsigned."},
			{Who: "Folded at the bottom of the tin", Hand: true, Pic: "recipe_tin", Text: "Amos. I'm sorry I said you were greedy. You're not. You only wanted to be sure she'd live. I was afraid she'd die in the dark out there with nobody to see her. I'll come out and see her this fall. I'll bring the recipe. J."},
			{Text: "\"She didn't, did she,\" Tess said. It wasn't a question. Nora shook her head. Every one of them had written it down, and none of them had said it. They had each been waiting for one of the others to go first."},
			{Text: "\"Clara Whitcomb's still alive,\" said Tess. \"Ninety-one. She does the quilting for the fair. Grandma said Clara knew the way to anything, but she'd only tell you in riddles.\" She took off her apron. \"I'm coming. I've got pies in the oven and I don't care.\""},
		},
		Journal: "June kept the secret of pressing the Gold. She wrote Amos an apology too, and never gave it to him."},

	{Title: "Riddles and Stitches", Place: "sewingroom", Where: "Clara Whitcomb's sewing room · October 27, 3:00 PM", Mode: modeRiddles, Goal: "Answer Clara's riddles", Key: "thimble", Puzzle: "quilt", PuzzleName: "The Harvest Quilt",
		Intro: []Page{
			{Text: "Clara Whitcomb was very small and very straight, and she was sitting at her quilting frame in a room so full of fabric that it was like walking into a paint box. She looked at Nora, and at Tess behind her, and put down her needle. \"Well,\" she said. \"It took you long enough.\""},
			{Text: "\"I'm the only one of us left,\" she said. \"I've been sitting in this chair for fifty years, waiting for one of those three to come and ask me. Not one of them did. Then they all went and died on me, and now their grandchildren are standing on my rug.\" Her chin wobbled once, and stopped. \"Sit down. You're blocking my light.\""},
			{Text: "She wouldn't simply tell them, of course. \"Amos made me promise,\" she said. \"Nobody hears it but from the four of us, together. But I never promised not to give hints.\" She was smiling for the first time. \"I've lost my thimble. I lose it every afternoon. If you can find it, I'll tell you what you need, in my own way.\""},
		},
		Middle: []Page{
			{Pic: "thimble", Text: "The thimble was silver and worn thin as paper on the top, and it had been in the button jar the whole time. Clara put it on and looked at it. \"June gave me this,\" she said. \"In 1969. She said it was so I'd stop sewing my fingers to the quilts.\""},
			{Text: "She pointed with her chin at a basket under the window. In it were two dozen quilt squares, each one pieced from patches of fall color, every edge a different pattern of leaves and apples and corn. \"I stitched the way into a quilt,\" she said. \"And after the four of us quarreled, I was so angry I cut it into squares. I never could bring myself to sew it back.\""},
			{Text: "\"Each edge matches the edge beside it,\" she said. \"Like people ought to. Put it together and you'll have your map.\""},
		},
		End: []Page{
			{Text: "When the last square went down, Clara reached over and smoothed it flat with both hands. It was a map. You could see the Pell farmhouse, and the mill, and the creek, and the back field stitched in tiny gold rows of corn. And in the very center of the field, in a circle of green, one little apple tree in yellow thread."},
			{Text: "\"The corn maze,\" said Tess. \"Amos planted the maze every fall. Every single fall, in the back field.\" Clara nodded. \"Fifty years of corn, so nobody would ever walk out into the middle of that field by accident. Only the paths he made. And there wasn't a path to the middle. He made sure of that.\""},
			{Who: "Stitched on the back of the quilt", Hand: true, Text: "For the four of us, and whoever comes after. The middle of the maze. Bring a lantern. C.W."},
			{Text: "\"I want to see her,\" Clara said. \"Before the fair is over. Before I'm over.\" She was already reaching for her cane. \"Tomorrow's the fair. Ray's running it. Go and get him, and get that boy from the orchard company too, if he's still hanging about. If I'm going to see that tree, I want witnesses.\""},
		},
		Journal: "Clara's quilt is a map. The Gold tree stands in the middle of the corn maze Amos planted every fall."},

	{Title: "The Harvest Fair", Place: "fair", Where: "Harlow County Harvest Fair · October 30, 5:15 PM", Mode: modeClose, Goal: "Search the fair by close-up", Key: "blue_ribbon", Puzzle: "hayride", PuzzleName: "Hayride Roads",
		Intro: []Page{
			{Text: "The Harvest Fair filled the fairground the way it had every October since 1889. There were pie tables and pumpkin scales, a hayride and a calf barn, and a jack-o'-lantern contest down one whole fence, every pumpkin grinning. Children in fox ears and bear ears and cardboard tractors ran in packs, with candy in their fists."},
			{Text: "Ray was in the announcer's booth, with a microphone that screeched every time he touched it. Lyle Danforth from the orchard company was there too, in a good coat and muddy shoes, holding a cider donut he hadn't touched. He was younger than Nora had expected, and he looked worried."},
			{Text: "\"Your grandfather told me no for six years,\" he said. \"Every spring I'd come out and ask, and he'd give me a cup of cider and say no. Then this summer you said yes.\" He looked down at the donut. \"I keep thinking I missed something he was trying to tell me.\""},
		},
		Middle: []Page{
			{Pic: "blue_ribbon", Text: "The ribbon was in a glass case in the exhibit hall, among a hundred others. Blue silk gone gray, 1970, Best Cider in Show. The card beneath it was hand lettered: Pressed by A. Pell, J. Abbott, I. Delgado and C. Whitcomb, from the Maple Lane Gold."},
			{Text: "Lyle read it over Nora's shoulder. \"The Gold,\" he said. \"That's the one. My great-grandmother used to talk about it. She said it was the best thing she ever tasted, and that it was gone.\" He looked at the freckled apple Nora took out of her pocket, and his face changed altogether."},
			{Text: "Then the rain came, all at once. The hayride wagons stuck fast in the mud between the barns, and the field down to the maze turned to soup. \"I've got hay for paths,\" Ray shouted over the drumming on the tent. \"But every stop needs just the right number of runs out of it, or the wagons'll jam. And no paths crossing! Nora, you draw maps. Draw me one!\""},
		},
		End: []Page{
			{Text: "The last path of hay went down, and the first wagon rolled through with a lurch and a cheer from the children in the back. It went straight down to the edge of the corn, where the maze began, and stopped. The maze was dark and tall, and it whispered."},
			{Text: "Clara was in the front of the wagon in a borrowed rain hat, with a quilt over her knees. Tess had brought pies. Ray had brought lanterns, a dozen of them, the old kind with real wicks. And Lyle had brought nothing at all, and looked like he knew it."},
			{Text: "\"It's past closing,\" said Ray. \"Nobody goes in the maze after dark. That's the rule. My rule.\" He looked at Clara. He handed her the first lantern. \"Well. Rules.\""},
		},
		Journal: "In 1970 the four friends won Best Cider in Show together, with the Gold. Now everyone is at the edge of the maze."},

	{Title: "The Middle of the Maze", Place: "maze", Where: "The Pell corn maze · October 30, 8:00 PM", Mode: modeLight, Goal: "Search the maze by lantern", Key: "skeleton_key", Puzzle: "acorns", PuzzleName: "Acorn Hop",
		Intro: []Page{
			{Text: "The corn stood two feet over their heads, and it rustled all the time, even when there was no wind. Their lanterns made little rooms of gold light, and the paths went off on every side into the dark. Somewhere ahead a hoot owl asked who they were, and nobody answered."},
			{Text: "Nora had the quilt map, and she'd drawn a hundred maps, but she had never drawn one by lantern light. Twice they came to a dead end. Once Ray walked straight into a scarecrow and apologized to it. Clara rode in a garden cart, which Lyle pushed, and directed everyone in a whisper that carried a mile."},
			{Text: "At last the path opened out into a clearing. There was a stump in the middle of it, as wide as a table, worn smooth. And beyond the stump was a wall of corn without any path through it at all. \"He didn't make a path,\" said Clara. \"He made a door.\""},
		},
		Middle: []Page{
			{Pic: "skeleton_key", Text: "The key was hanging on a nail on the scarecrow's post, as if he'd only just left it there. Big and black, the old kind. Lyle found it, and stood holding it in the lantern light without a word."},
			{Text: "The stump had a game carved into its top. A cross of little holes, with an acorn in every one but the middle. \"Acorn Hop,\" said Clara, and laughed out loud, the first time any of them had heard her laugh. \"We played it every fall while the cider settled. You hop one acorn over another into an empty hole, and take away the one you jumped. Amos never could finish with one left.\""},
			{Text: "There was a keyhole in the side of the stump, under the lip, and a brass plate beside it that someone had scratched with a nail. Leave one, it said. In the middle."},
		},
		End: []Page{
			{Text: "The last acorn hopped home into the center, and the key turned, and the whole top of the stump lifted on a hinge. Inside, in an oilskin pouch, were four letters. They were addressed to Ike, to June, to Clara and to Nora."},
			{Who: "The letter addressed to Nora", Hand: true, Text: "If you've found this, you found the others. I was too stubborn to go to them. Every fall I sorted the crates and planted the maze and waited. They're behind the corn. Two trees, and they bear every year. Don't sell them, Nora. Give them back to the Lane. The Lane is all of us. Grandpa"},
			{Text: "Behind the stump, the corn had been planted so thick that you could only see it was a door when you put your hand against it and it swung open. Beyond it was a little square of old orchard, walled in with stone, and in it, in the dark, two crooked trees. Their branches were bent nearly to the ground. Even by lantern light, you could see that they were heavy with gold."},
			{Text: "Nobody said anything for a while. Then Clara said, \"Tomorrow's Halloween.\" She blew her nose. \"We'll do it properly. The whole Lane. With lanterns.\""},
		},
		Journal: "Amos's letters were hidden in the stump at the middle of the maze. Behind the corn, two Gold trees are still bearing."},

	{Title: "The Lantern Walk", Place: "orchard", Where: "The old Pell orchard · Halloween, 6:30 PM", Mode: modeMixed, Goal: "Get the orchard ready for the Lantern Walk", Key: "gold_apple", Puzzle: "lanterns", PuzzleName: "Lantern Light",
		Intro: []Page{
			{Text: "Word goes around a small town faster than wind. By Halloween evening the whole of Maple Lane seemed to know that there was gold in the Pell back field. Ray mowed a straight path through the corn. Every jack-o'-lantern from the fair contest came down to line it, grinning, two by two."},
			{Text: "And the people came: farmers and teachers and the volunteers from the schoolhouse and the band from the fair, and trick-or-treaters in their costumes, a fox and a bear and a ladybug, a scarecrow and a whole family of dalmatians. They came with lanterns, and with pails for candy, and they walked out into the field where nobody had walked for fifty years."},
			{Text: "Tess had baked all night. Ray had a press on the back of his truck. Clara had a front-row seat in the garden cart, with three quilts. And Nora had her grandfather's letter in her coat pocket, and the papers from the orchard company in the other, and she still hadn't decided what to do about either one."},
		},
		Middle: []Page{
			{Pic: "gold_apple", Text: "The first apple fell into Clara's lap, of its own accord, while everybody was looking the other way. She held it up in the lantern light, small and freckled and golden. Then she gave it to the littlest trick-or-treater, a girl dressed as a bumblebee, who took one bite and stopped dead with her eyes wide."},
			{Text: "Then the lanterns had to be hung. The old orchard rows were crooked and dark, with stone walls between them, and Ray only had so many lanterns to go around. \"Light every path,\" Clara directed from her cart. \"But don't hang two where they'll shine in each other's faces. They squabble. And mind the numbered posts, they've each got their own ideas.\""},
		},
		End: []Page{
			{Text: "The last lantern went up, and the whole orchard bloomed with light. Rows of grinning jack-o'-lanterns, a hundred swinging lamps, and in the middle, two old trees shining gold. Somebody started clapping, and it went all the way down the rows and back."},
			{Text: "They pressed the Gold at the mill that night, with June's recipe, four cups exactly to the crock. Everybody took a turn on the press handle. Clara had the first cup. She drank it all, every drop, and handed the cup back, and said, \"Well. It's about time.\" Then she cried, and so did everyone, and that was all right."},
			{Text: "Lyle Danforth had the second cup. He looked at it a long time. Then he took the papers out of Nora's coat pocket, because she'd forgotten she was holding them, and tore them neatly in half. \"I'd like to order forty gallons,\" he said. \"For a start. If the mill is taking orders.\""},
			{Text: "It was. Ray said the Gold would go in the fair every fall from now on, under four names. Tess said she'd need a lot more pie tins. Nora stood at her grandfather's press in his coat, with the sleeves rolled up, and found that she knew exactly what everything in the mill was for."},
			{Text: "In the morning she sat down at his desk and wrote three notes, to a farmer and a baker and a quilter, and walked down Maple Lane in the frost, and put each one into a hand."},
			{Hand: true, Pic: "gold_apple", Text: "Same time next fall. Bring your crates. Nora"},
		},
		Journal: "The whole Lane walked out to the Gold trees on Halloween night. The mill stays, and the cider belongs to everyone."},
}

var riddles = map[string]string{
	// Clara's sewing room
	"thimble": "I wear a silver cap so your finger doesn't have to.", "thread": "I'm long and thin and I hold everything together.", "scissors": "Two blades that only work when they cross each other.", "button": "I have four holes and I'm still holding on.",
	"pincushion": "I look like a tomato, and I'm full of points.", "yarn_ball": "Roll me away and I'll come back as a sweater.", "knit_hat": "I'm made of loops and I keep your ideas warm.", "scarf": "I wrap around you twice in October.",
	"mitten": "I'm a glove that won't let your fingers out to play.", "spectacles": "Two glass eyes that help two real ones.", "magnifier": "I make a little thing a big deal.", "locket": "I'm a heart that opens, with a face inside.",
	"ring": "No beginning, no end, and one stone to show for it.", "music_box": "Open my lid and a tiny dancer spins to my song.", "teacup": "I have a handle, a saucer, and a habit of four o'clock.", "hand_mirror": "Look in me and you'll see who's looking.",
	"comb": "I've got plenty of teeth and I never bite.", "pearls": "Every one of us started as something annoying an oyster.", "fan": "Open me and I make a small wind for a warm face.", "umbrella": "I go up when the rain comes down.",
	"cane": "I'm a third leg for a lady with two.", "wristwatch": "I hold on to your arm and tell you you're late.", "butterfly": "I'll never fly off, though I'm pinned to your coat.", "photograph": "I keep one moment still forever.",
	"letter": "I travel the whole country in a paper coat, with a stamp for a ticket.", "candlestick": "I hold a little flame up high and never get burned.", "hourglass": "My sand runs down, and when I'm empty, you turn me over.", "owl": "I ask the same question all night long.",
	"corn_doll": "I was the husk of supper, and now I'm somebody's friend.", "teddy": "Stuffed full, but I never eat a thing.", "perfume": "Open me and a garden gets out.", "spool": "I'm wound up, but I never lose my temper.",
	// the orchard on Halloween
	"gold_apple": "I'm small and freckled and fifty years late.", "candy_pail": "I grin all evening and I'm hungry for sweets.", "wrapped_candy": "Twist my ends and you'll find a treat in the middle.", "candy_corn": "Three stripes of color and not a single kernel.",
	"caramel_apple": "A fruit on a stick with a sticky coat.", "lollipop": "I get smaller the more you like me.", "fox_mask": "Put me on and you'll be as clever as you look.", "acorn": "I wear a little cap and I'll grow into an oak.",
	"pinecone": "I'm all scales and no fish.", "maple_leaf": "Green all summer, red all fall, and I'll come down to see you.", "birdhouse": "A house with a round front door and tenants who fly.", "watering_can": "I give a garden a drink through my long nose.",
	"cider_jug": "I hold the best of the orchard, with one finger through my ear.", "pear": "I'm round at the bottom and I narrow at the top, and I'm not a bell.", "kite": "Hold my string or I'm gone with the wind.", "pinwheel": "Blow on me and I'll spin like a little windmill.",
	"kazoo": "Hum into me and I'll do the singing.", "flashlight": "Give me two batteries and I'll poke a hole in the dark.", "binoculars": "Two tubes that bring the far hills close.", "compass": "I always know which way is north, and I tell you every time.",
	"harmonica": "You breathe in, you breathe out, and either way I sing.", "sunflower": "I turn my face to follow the sun.", "horseshoe": "I bring luck, if you hang me the right way up.", "squirrel": "I hide my supper all over the yard and forget where.",
	"mushroom": "An umbrella for the beetles.", "oak_leaf": "My edges go in and out like a coastline.", "seed_packet": "A whole garden in a paper envelope.", "pocketknife": "I fold up to fit in your pocket, and I come out sharp.",
}
