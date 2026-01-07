import os
from openai import OpenAI


os.environ["OPENAI_API_KEY"] = "your_openai_api_key_here"
# remove the api key before uploading to public repos
client = OpenAI()


# TOOL 1: Get REAL destination data from Wikipedia
def get_destination_info(location):
    """
    Returns accurate, travel-focused information about a destination.
    Safe replacement for Wikipedia-based implementation.
    """

    if not location or not isinstance(location, str):
        return "Invalid destination provided."

    prompt = f"""
You are a professional travel guide.

Provide accurate and factual travel information for the destination below.

Destination: {location}

Include:
- Country
- Why it is famous
- Top attractions (2–3)
- Best time to visit

Rules:
- If the destination does not exist, clearly say so.
- Do NOT guess.
- Keep the response concise and accurate.
"""

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3
        )

        return response.choices[0].message.content.strip()

    except Exception as e:
        return f"Error fetching destination information: {str(e)}"

# TOOL2: Budget calculate (accounts for number of persons)
def calculate_budget(total_budget, days, num_persons=1):
    # Allocate budget properly so total never exceeds input budget
    travel_total = int(total_budget * 0.30)  # 30% for travel (all persons)
    hotel_total = int(total_budget * 0.40)   # 40% for hotel (shared)
    food_total = int(total_budget * 0.20)    # 20% for food (all persons)
    local_travel_total = int(total_budget * 0.10)  # 10% for local travel (all persons)
    
    return {
        "Travel (total)": travel_total,
        "Travel (per person)": travel_total // num_persons,
        "Hotel (total)": hotel_total,
        "Hotel (per day)": hotel_total // days,
        "Food (total)": food_total,
        "Food (per person per day)": food_total // (days * num_persons),
        "Local Travel (total)": local_travel_total,
        "Local Travel (per person per day)": local_travel_total // (days * num_persons),
        "Grand Total": travel_total + hotel_total + food_total + local_travel_total
    }

# TOOL3: Day Wise Plan (Context-Aware)
COASTAL_CITIES = {
    "goa", "mumbai", "chennai", "kochi", "puri", "vizag", "visakhapatnam",
    "pondicherry", "puducherry", "kovalam", "varkala", "alleppey", "mangalore",
    "gokarna", "andaman", "lakshadweep", "diu", "daman", "mahabalipuram",
    "phuket", "bali", "maldives", "dubai", "sydney", "miami", "barcelona",
    "nice", "cancun", "honolulu", "rio de janeiro", "cape town"
}

def generate_itinerary(location, days):
    location_lower = location.lower()
    is_coastal = location_lower in COASTAL_CITIES
    
    # Activities for coastal destinations (expanded list)
    coastal_activities = [
        f"Arrive at {location} and check into hotel, evening beach walk",
        f"Explore famous beaches of {location}",
        f"Water sports - jet skiing, parasailing, banana boat ride",
        f"Sunset cruise or boat ride",
        f"Visit historical places and heritage sites in {location}",
        f"Local market and authentic seafood tour",
        f"Snorkeling or scuba diving experience",
        f"Lighthouse and coastal viewpoints photography tour",
        f"Day trip to nearby islands or hidden beaches",
        f"Relaxation spa day and beach shopping",
        f"Beach camping or bonfire night",
        f"Island hopping adventure",
        f"Kayaking and paddleboarding",
        f"Visit local fishing villages and interact with locals",
        f"Departure day - last minute shopping and farewell"
    ]
    
    # Activities for non-coastal destinations (expanded list)
    non_coastal_activities = [
        f"Arrive at {location} and check into hotel, evening city walk",
        f"Visit famous monuments and landmarks in {location}",
        f"Explore historical places and museums",
        f"Local street food and market tour",
        f"Visit temples, forts or cultural heritage sites",
        f"Day trip to nearby attractions and scenic spots",
        f"Shopping at famous markets and malls",
        f"Nature walk, parks or garden visit",
        f"Art galleries, cultural centers and local performances",
        f"Local cuisine cooking class or food workshop",
        f"Photography tour of iconic spots",
        f"Adventure activities - trekking, cycling or camping",
        f"Visit local villages and experience rural life",
        f"Relaxation and spa day",
        f"Departure day - last minute shopping and farewell"
    ]
    
    activities = coastal_activities if is_coastal else non_coastal_activities

    itinerary = ""
    for day in range(days):
        if day == 0:
            # First day - arrival
            itinerary += f"   Day {day + 1}: {activities[0]}\n"
        elif day == days - 1:
            # Last day - departure
            itinerary += f"   Day {day + 1}: {activities[-1]}\n"
        else:
            # Middle days - pick from activities (skip first and last)
            activity_index = ((day - 1) % (len(activities) - 2)) + 1
            itinerary += f"   Day {day + 1}: {activities[activity_index]}\n"
    
    return itinerary

class TravelPlanningAgent:
    def __init__(self, location, days, budget, origin_city="delhi", num_persons=1):
        self.location = location
        self.days = days
        self.budget = budget
        self.origin_city = origin_city
        self.num_persons = num_persons

    def execute(self):

        destination_info = get_destination_info(self.location)
        budget_plan = calculate_budget(self.budget, self.days, self.num_persons)
        itinerary = generate_itinerary(self.location, self.days)
        
        # Calculate per-person budget
        per_person_budget = self.budget // self.num_persons

        travel_plan = f"""

{'='*60}
              AI TRAVEL PLANNING AGENT
{'='*60}

📍 TRIP DETAILS:
   Origin: {self.origin_city.title()}
   Destination: {self.location.title()}
   Duration: {self.days} days
   Number of Travelers: {self.num_persons} person(s)
   Total Budget: ₹{self.budget:,}

{'='*60}
ABOUT DESTINATION:
{'='*60}
{destination_info}

{'='*60}
💰 BUDGET BREAKDOWN (for {self.num_persons} person(s), {self.days} days):
{'='*60}
   Per Person Budget: ₹{per_person_budget:,}
   
   ✈️  Travel Cost: ₹{budget_plan['Travel (total)']:,} (₹{budget_plan['Travel (per person)']:,} per person)
   🏨 Hotel Cost: ₹{budget_plan['Hotel (total)']:,} (₹{budget_plan['Hotel (per day)']:,} per day)
   🍽️  Food Cost: ₹{budget_plan['Food (total)']:,} (₹{budget_plan['Food (per person per day)']:,} per person/day)
   🚕 Local Travel: ₹{budget_plan['Local Travel (total)']:,} (₹{budget_plan['Local Travel (per person per day)']:,} per person/day)
   
   ────────────────────────────────────
   💵 ESTIMATED TOTAL: ₹{budget_plan['Grand Total']:,}
   📊 WITHIN BUDGET: ✅ Yes

{'='*60}
📅 DAY-WISE ITINERARY:
{'='*60}
{itinerary}
{'='*60}
"""
        return travel_plan


def main():
    while True:
        print("\n" + "="*60)
        print("           AI TRAVEL PLANNING AGENT")
        print("="*60)
        print("\n1. Plan a New Trip")
        print("2. Get Destination Info")
        print("3. Quick Budget Calculator")
        print("4. Exit")
        print("="*60)
        
        choice = input("\nEnter your choice (1-4): ").strip()
        
        if choice == "1":
            print("\n--- PLAN YOUR TRIP ---")
            origin_city = input("Enter your origin city (e.g., Delhi): ")
            location = input("Enter travel destination (e.g., Goa): ")
            num_persons = int(input("Enter number of travelers: "))
            days = int(input("Enter number of days: "))
            budget_input = input("Enter total budget (INR): ")
            budget = int(budget_input.replace(',', ''))
            
            print("\n⏳ Fetching travel data... Please wait...")
            agent = TravelPlanningAgent(location, days, budget, origin_city, num_persons)
            result = agent.execute()
            print(result)
            
        elif choice == "2":
            location = input("Enter destination name: ")
            print("\n⏳ Fetching destination info...")
            info = get_destination_info(location)
            print("\n--- DESTINATION INFO ---")
            print(info)
            
        elif choice == "3":
            print("\n--- QUICK BUDGET CALCULATOR ---")
            num_persons = int(input("Enter number of travelers: "))
            days = int(input("Enter number of days: "))
            budget_input = input("Enter total budget (INR): ")
            budget = int(budget_input.replace(',', ''))
            
            budget_plan = calculate_budget(budget, days, num_persons)
            
            print(f"\n{'='*50}")
            print(f"BUDGET BREAKDOWN for {num_persons} person(s), {days} days:")
            print(f"{'='*50}")
            print(f"  ✈️  Travel Cost: ₹{budget_plan['Travel (total)']:,}")
            print(f"      (₹{budget_plan['Travel (per person)']:,} per person)")
            print(f"  🏨 Hotel Cost: ₹{budget_plan['Hotel (total)']:,}")
            print(f"      (₹{budget_plan['Hotel (per day)']:,} per day)")
            print(f"  🍽️  Food Cost: ₹{budget_plan['Food (total)']:,}")
            print(f"      (₹{budget_plan['Food (per person per day)']:,} per person/day)")
            print(f"  🚕 Local Travel: ₹{budget_plan['Local Travel (total)']:,}")
            print(f"      (₹{budget_plan['Local Travel (per person per day)']:,} per person/day)")
            print(f"{'='*50}")
            print(f"  💵 TOTAL: ₹{budget_plan['Grand Total']:,}")
            print(f"{'='*50}")
            
        elif choice == "4":
            print("\nThank you for using AI Travel Planner! Safe travels! ✈️")
            break
            
        else:
            print("\n❌ Invalid choice. Please enter 1-4.")
        
        input("\nPress Enter to continue...")

if __name__ == "__main__":
    main()