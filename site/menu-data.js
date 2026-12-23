/* ==========================================================================
   LA CARTE DE CACAO — c'est le seul fichier à modifier pour changer la carte.

   Un plat :  { n:'Nom', ar:'الاسم', p:650 }
     n   nom affiché en français et en anglais        ar  nom en arabe
     p   prix en dinars                               d   description [fr, ar, en]
     m   nom du modèle 3D (dossier /3d) — à enlever si le plat n'a pas de 3D
     off:1   plat épuisé aujourd'hui (il reste visible, grisé)
   ========================================================================== */
window.CACAO = {
  instagram: 'https://www.instagram.com/cacao_coffee_brunch_pastry/',
  phone: '0557 43 80 40',

  sections: [
    { id: 'brunch', t: ['Petit-déj', 'فطور', 'Breakfast'], groups: [
      { t: ['French toast', 'فرانش توست', 'French toast'], items: [
        { n: 'Tiramisu French Toast', ar: 'فرانش توست تيراميسو', p: 650, m: 'tiramisu-toast', d: ['Brioche, crème et cacao', 'بريوش، كريمة وكاكاو', 'Brioche, cream and cocoa'] },
        { n: 'Almond Crunch Toast', ar: 'توست اللوز المقرمش', p: 650 },
        { n: 'Rosey French Toast', ar: 'فرانش توست روزي', p: 700 },
        { n: 'Choco Chip French Toast', ar: 'فرانش توست بحبات الشوكولاتة', p: 800 } ] },
      { t: ['Formules du matin', 'صينيات الصباح', 'Breakfast sets'], items: [
        { n: 'Turkish Breakfast', ar: 'فطور تركي', p: 1600, m: 'turkish', d: ['Simit, œufs à la turque, mozzarella, concombre, tomate, olives vertes et noires, confiture, fruits, thé turc', 'سميط، بيض تركي، موزاريلا، خيار، طماطم، زيتون أخضر وأسود، مربى، فواكه، شاي تركي', 'Simit, Turkish eggs, mozzarella, cucumber, tomato, green and black olives, jam, fruit, Turkish tea'] },
        { n: 'Healthy Breakfast', ar: 'فطور صحي', p: 1700, d: ['Œufs brouillés, yaourt, assiette de fruits, smoothie aux dattes', 'بيض مخفوق، ياغورت، طبق فواكه، سموذي التمر', 'Scrambled eggs, yogurt, fruit plate, date smoothie'] },
        { n: 'Golden Morning', ar: 'غولدن مورنينغ', p: 2000, d: ['Croissant salé, œufs, fruits, fromage, jus, thé ou café', 'كرواسون مالح، بيض، فواكه، جبن، عصير، شاي أو قهوة', 'Savory croissant, eggs, fruit, cheese, juice, tea or coffee'] },
        { n: 'Dziri Breakfast', ar: 'فطور دزيري', p: 1200, d: ['Msemen, miel, chocolat, confiture, beurre, café au lait', 'مسمن، عسل، شوكولاتة، مربى، زبدة، قهوة بالحليب', 'Msemen, honey, chocolate, jam, butter, coffee with milk'] } ] },
      { t: ['Benedict brioche', 'بينيديكت بريوش', 'Benedict brioche'], items: [
        { n: 'Smoked Salmon Benedict', ar: 'بينيديكت السلمون المدخن', p: 1400 },
        { n: 'Caprese Benedict', ar: 'بينيديكت كابريزي', p: 1100 },
        { n: 'Avocado Benedict', ar: 'بينيديكت الأفوكادو', p: 1300 },
        { n: 'Mediterranean Benedict', ar: 'بينيديكت متوسطي', p: 1200 } ] },
      { t: ['Sweet porridge', 'بوريدج حلو', 'Sweet porridge'], items: [
        { n: 'Yaourt Granola Bowl', ar: 'ياغورت وغرانولا', p: 900, m: 'granola', d: ['Yaourt, granola, fruits', 'ياغورت، غرانولا، فواكه', 'Yogurt, granola, fruit'] },
        { n: 'Chocolate Dates', ar: 'شوكولاتة وتمر', p: 1100 } ] },
      { t: ['Croissant sucré', 'كرواسون حلو', 'Sweet croissant'], items: [
        { n: 'Banana Chocolate', ar: 'موز وشوكولاتة', p: 800, m: 'choco-croissant', d: ['Croissant, chocolat, banane', 'كرواسون، شوكولاتة، موز', 'Croissant, chocolate, banana'] },
        { n: 'Cream Cheese & Fruits', ar: 'كريم تشيز وفواكه', p: 950 },
        { n: 'Croissant Crème Brûlée', ar: 'كرواسون كريم بروليه', p: 500 } ] } ] },

    { id: 'sale', t: ['Salé', 'مالح', 'Savory'], groups: [
      { t: ['Toasts', 'توست', 'Toasts'], items: [
        { n: 'Avocado Toast', ar: 'توست الأفوكادو', p: 1300, m: 'avocado-toast', d: ['Pain, cream cheese, avocat, œuf poché, feta', 'خبز، كريم تشيز، أفوكادو، بيض مسلوق، فيتا', 'Bread, cream cheese, avocado, poached egg, feta'] },
        { n: 'Mushroom', ar: 'توست الفطر', p: 900, m: 'mushroom-toast', d: ['Pain, cream cheese, champignons', 'خبز، كريم تشيز، فطر', 'Bread, cream cheese, mushrooms'] },
        { n: 'Smoked Salmon Toast', ar: 'توست السلمون المدخن', p: 1500, d: ['Pain, cream cheese, saumon fumé, tomates cerises', 'خبز، كريم تشيز، سلمون مدخن، طماطم كرزية', 'Bread, cream cheese, smoked salmon, cherry tomatoes'] },
        { n: 'Avocado & Salmon Toast', ar: 'توست الأفوكادو والسلمون', p: 1800, d: ['Pain, cream cheese, saumon fumé, avocat, tomates cerises', 'خبز، كريم تشيز، سلمون مدخن، أفوكادو، طماطم كرزية', 'Bread, cream cheese, smoked salmon, avocado, cherry tomatoes'] },
        { n: 'Caprese', ar: 'كابريزي', p: 800, d: ['Pain, cream cheese, tomate, mozzarella, basilic', 'خبز، كريم تشيز، طماطم، موزاريلا، ريحان', 'Bread, cream cheese, tomato, mozzarella, basil'] },
        { n: 'Melted Cheese Chicken', ar: 'دجاج بالجبن الذائب', p: 1000, d: ['Pain, cream cheese, poulet', 'خبز، كريم تشيز، دجاج', 'Bread, cream cheese, chicken'] },
        { n: 'Scrambled Eggs Toast', ar: 'توست البيض المخفوق', p: 600, d: ['Pain, cream cheese, champignons', 'خبز، كريم تشيز، فطر', 'Bread, cream cheese, mushrooms'] },
        { n: 'Halloumi Toast', ar: 'توست الحلومي', p: 900 } ] },
      { t: ['Croissant salé', 'كرواسون مالح', 'Savory croissant'], items: [
        { n: 'Scrambled Eggs & Cheese', ar: 'بيض مخفوق وجبن', p: 800, m: 'egg-croissant', d: ['Croissant, œufs brouillés, fromage', 'كرواسون، بيض مخفوق، جبن', 'Croissant, scrambled eggs, cheese'] },
        { n: 'Avocado & Fried Egg', ar: 'أفوكادو وبيض مقلي', p: 1500 },
        { n: 'Chicken & Cheese', ar: 'دجاج وجبن', p: 1200 },
        { n: 'Mushroom & Cheese', ar: 'فطر وجبن', p: 1000 },
        { n: 'Cheese & Tomato', ar: 'جبن وطماطم', p: 900 } ] },
      { t: ['Burrata', 'بوراتا', 'Burrata'], items: [
        { n: 'Burrata Caprese', ar: 'بوراتا كابريزي', p: 1500, m: 'burrata', d: ['Burrata, salade, tomates', 'بوراتا، سلطة، طماطم', 'Burrata, salad, tomatoes'] },
        { n: 'Burrata Garden', ar: 'بوراتا غاردن', p: 1200 },
        { n: 'Burrata Avocado', ar: 'بوراتا أفوكادو', p: 1800 } ] },
      { t: ['Bagels', 'بيغل', 'Bagels'], items: [
        { n: 'Salmon', ar: 'سلمون', p: 1500 },
        { n: 'Avocado', ar: 'أفوكادو', p: 1300 },
        { n: 'Chicken', ar: 'دجاج', p: 1200 },
        { n: 'Eggs', ar: 'بيض', p: 500 } ] } ] },

    { id: 'desserts', t: ['Desserts', 'حلويات', 'Desserts'], groups: [
      { t: ['', '', ''], items: [
        { n: 'Cinnamon', ar: 'سينامون', p: 450, m: 'cinnamon', d: ['Roulé à la cannelle, ici à la pistache', 'لفائف القرفة، هنا بالفستق', 'Cinnamon roll, shown here with pistachio'] },
        { n: 'Slice Cake', ar: 'قطعة كعك', p: 600, m: 'slice-cake', d: ['Red velvet, selon le jour', 'ريد فيلفيت، حسب اليوم', 'Red velvet, depending on the day'] },
        { n: 'Chocolate Dubai', ar: 'شوكولاتة دبي', p: 600, m: 'chocolate-dubai', d: ['En boîte : biscuit cacao, crème et pistache', 'في علبة: كعك الكاكاو، كريمة وفستق', 'In a box: cocoa sponge, cream and pistachio'] },
        { n: 'Cake Dubaï', ar: 'كعكة دبي', p: 600, m: 'dubai', d: ['Chocolat et pistache', 'شوكولاتة وفستق', 'Chocolate and pistachio'] },
        { n: 'Pavlova', ar: 'بافلوفا', p: 500, m: 'pavlova', d: ['Meringue, crème, myrtilles', 'ميرانغ، كريمة، توت أزرق', 'Meringue, cream, blueberries'] },
        { n: 'Cake Roll', ar: 'كيك رول', p: 450, m: 'cake-roll', d: ['Biscuit roulé, crème, fraises', 'كعك ملفوف، كريمة، فراولة', 'Rolled sponge, cream, strawberries'] },
        { n: 'Tiramisu', ar: 'تيراميسو', p: 600 },
        { n: 'Saint Sébastien', ar: 'سان سيباستيان', p: 650 },
        { n: 'Cheesecake Pistache', ar: 'تشيز كيك الفستق', p: 600 },
        { n: 'Cheesecake Choco', ar: 'تشيز كيك الشوكولاتة', p: 550 },
        { n: 'Fondant (extra)', ar: 'فوندان', p: 550 },
        { n: 'Trompe-l’œil', ar: 'ترومب لوي', p: 500 },
        { n: 'Cookies', ar: 'كوكيز', p: 450 },
        { n: 'Fraisier', ar: 'فريزييه', p: 450 },
        { n: 'Brownies', ar: 'براونيز', p: 400 },
        { n: 'Crème Brûlée', ar: 'كريم بروليه', p: 350 },
        { n: 'Pudding Cup', ar: 'كوب بودينغ', p: 350 } ] } ] },

    /* PRIX DES BOISSONS À CONFIRMER PAR CACAO : ils ne figurent pas sur la carte imprimée. */
    { id: 'boissons', t: ['Boissons', 'مشروبات', 'Drinks'], groups: [
      { t: ['Mojitos', 'موخيتو', 'Mojitos'], note: ['Sans alcool', 'بدون كحول', 'Alcohol-free'], items: [
        { n: 'Mojito Sunset', ar: 'موخيتو سانست', p: 500, m: 'mojito-sunset' },
        { n: 'Mojito Maldive', ar: 'موخيتو مالديف', p: 500, m: 'mojito-maldive' },
        { n: 'Mojito Tunisien', ar: 'موخيتو تونسي', p: 450 },
        { n: 'Mojito Natural', ar: 'موخيتو ناتورال', p: 400 } ] },
      { t: ['Glacés', 'مشروبات مثلجة', 'Iced'], items: [
        { n: 'Iced Pistachio Latte', ar: 'لاتيه فستق مثلج', p: 550, m: 'iced-pistachio' },
        { n: 'Iced Coffee', ar: 'قهوة مثلجة', p: 400, m: 'iced-coffee' },
        { n: 'Iced Cinnamon Latte', ar: 'لاتيه قرفة مثلج', p: 500 },
        { n: 'Iced Matcha', ar: 'ماتشا مثلج', p: 550 },
        { n: 'Iced Tea', ar: 'شاي مثلج', p: 300 } ] },
      { t: ['Milkshakes et smoothies', 'ميلك شيك وسموذي', 'Milkshakes and smoothies'], items: [
        { n: 'Milkshake', ar: 'ميلك شيك', p: 600, m: 'milkshake', d: ['Banane, fraise, Nutella', 'موز، فراولة، نوتيلا', 'Banana, strawberry, Nutella'] },
        { n: 'Smoothie', ar: 'سموذي', p: 550 } ] },
      { t: ['Chauds', 'مشروبات ساخنة', 'Hot'], art: 'mug', items: [
        { n: 'Espresso', ar: 'إسبريسو', p: 150 },
        { n: 'Double Espresso', ar: 'دبل إسبريسو', p: 250 },
        { n: 'Americano', ar: 'أمريكانو', p: 200 },
        { n: 'Pistachio Latte', ar: 'لاتيه الفستق', p: 450 },
        { n: 'Matcha Latte', ar: 'ماتشا لاتيه', p: 500 } ] } ] }
  ]
};
